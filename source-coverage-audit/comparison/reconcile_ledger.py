#!/usr/bin/env python3
"""Alternative SQLite relational ledger, using ordinary GROUP BY and joins.
Only frozen inputs are read. Does not import the candidate or load the expected receipts.
The author is not independent/blinded; no human timing comparison.
"""
import argparse,json,sqlite3
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
ROOT=Path(__file__).resolve().parents[1]
def key(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
SQL="""
CREATE TABLE inventory (position INTEGER, id TEXT, coordinate TEXT, stratum TEXT, fingerprint TEXT);
CREATE TABLE observations (position INTEGER, rid TEXT, id TEXT, coordinate TEXT, instant TEXT, kind TEXT, recovery TEXT, event TEXT, examination TEXT, depth TEXT, disposition TEXT, literal TEXT, event_reading TEXT);
CREATE VIEW inventory_counts AS SELECT *, 
 (SELECT COUNT(*) FROM inventory b WHERE b.id=a.id) id_count,
 (SELECT COUNT(*) FROM inventory b WHERE b.coordinate=a.coordinate) coordinate_count
 FROM inventory a;
CREATE VIEW binding AS SELECT o.*, CASE
 WHEN (SELECT COUNT(DISTINCT literal) FROM observations t WHERE t.rid=o.rid)>1 THEN 'conflicting_record_id'
 WHEN EXISTS(SELECT 1 FROM observations t WHERE t.position<o.position AND t.literal=o.literal) THEN 'duplicate_exact'
 WHEN EXISTS(SELECT 1 FROM inventory_counts i WHERE (i.id=o.id OR i.coordinate=o.coordinate) AND (i.id_count>1 OR i.coordinate_count>1)) THEN 'ambiguous_inventory_binding'
 WHEN EXISTS(SELECT 1 FROM inventory i WHERE i.id=o.id AND i.coordinate=o.coordinate) THEN 'matched'
 WHEN EXISTS(SELECT 1 FROM inventory i WHERE i.id=o.id OR i.coordinate=o.coordinate) THEN 'coordinate_mismatch'
 ELSE 'outside_inventory' END standing FROM observations o;
CREATE VIEW matched AS SELECT * FROM binding WHERE standing='matched';
CREATE VIEW events AS SELECT id,event,MIN(instant) instant, MIN(examination) examination, MIN(depth) depth, MIN(disposition) disposition, COUNT(DISTINCT event_reading) variants FROM matched WHERE kind='examination' GROUP BY id,event;
CREATE VIEW latest_exam AS SELECT * FROM (
 SELECT *,ROW_NUMBER() OVER (PARTITION BY id ORDER BY instant DESC,event) seq FROM events WHERE variants=1 AND examination='recorded') WHERE seq=1;
CREATE VIEW latest_rec AS SELECT * FROM (
 SELECT *,ROW_NUMBER() OVER(PARTITION BY id ORDER BY instant DESC,position DESC) seq FROM matched WHERE kind='recovery') WHERE seq=1;
CREATE VIEW event_tally AS SELECT id,SUM(CASE WHEN variants=1 AND examination='recorded' THEN 1 ELSE 0 END) recorded_events,
 MAX(CASE WHEN variants>1 THEN 1 ELSE 0 END) contested,
 MAX(CASE WHEN variants=1 AND examination='explicitly_skipped' THEN 1 ELSE 0 END) skipped FROM events GROUP BY id;
CREATE VIEW ledger AS SELECT i.position,i.id occurrence_id,COALESCE(r.recovery,'unresolved') recovery_current_as_recorded,
 CASE WHEN t.contested=1 THEN 'contested' WHEN t.recorded_events>0 THEN 'recorded' WHEN t.skipped=1 THEN 'explicitly_skipped' ELSE 'no_record' END examination_standing,
 CASE WHEN t.contested=1 THEN 'contested' ELSE COALESCE(e.depth,'not_applicable') END depth,
 CASE WHEN t.contested=1 THEN 'contested' ELSE COALESCE(e.disposition,'not_applicable') END disposition,
 i.stratum,COALESCE(t.recorded_events,0) distinct_recorded_examination_events,
 CASE WHEN t.contested=1 THEN 'contested_as_recorded'
 WHEN r.recovery='unavailable' AND e.instant<r.instant THEN 'historical_examination_with_current_non_recovery_as_recorded'
 WHEN EXISTS(SELECT 1 FROM matched m WHERE m.id=i.id) THEN 'as_of_recorded'
 ELSE 'unresolved' END temporal_standing
 FROM inventory i LEFT JOIN event_tally t ON i.id=t.id LEFT JOIN latest_exam e ON i.id=e.id LEFT JOIN latest_rec r ON i.id=r.id;
"""
def audit(x):
    with sqlite3.connect(':memory:') as con:
        con.row_factory=sqlite3.Row
        con.executescript(SQL)
        inv=x['inventory']
        for p,i in enumerate(inv['items']):
            con.execute('INSERT INTO inventory VALUES (?,?,?,?,?)',(p,i['occurrence_id'],key(i['coordinate']),i['stratum'],i['content_sha256_as_supplied']))
        for p,r in enumerate(x['records']):
            con.execute('INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',(p,r['record_id'],r['occurrence_id'],key(r['coordinate']),r['observed_at'],r['kind'],r.get('recovery'),r.get('event_id'),r.get('examination'),r.get('depth'),r.get('disposition'),key(r),key([r.get(k) for k in ('observed_at','examination','depth','disposition')])))
        ambiguities=[r[0] for r in con.execute('SELECT id FROM inventory_counts WHERE id_count>1 OR coordinate_count>1 ORDER BY position')]
        ambiguities=list(dict.fromkeys(ambiguities))
        d=None if ambiguities else con.execute('SELECT COUNT(*) FROM inventory').fetchone()[0]
        bindings=[dict(r) for r in con.execute('SELECT position,rid record_id,standing FROM binding ORDER BY position')]
        rows=[]
        if d is not None:
            for r in con.execute('SELECT * FROM ledger ORDER BY position'):
                obj=dict(r); obj.pop('position')
                obj['matched_record_positions']=[p[0] for p in con.execute('SELECT position FROM matched WHERE id=? ORDER BY position',(obj['occurrence_id'],))]
                rows.append(obj)
        by_axis=None; strata=None; n=events=None; fraction=pct=None
        deriv=inv['derivation_as_supplied']
        if d is None: ps='undefined_ambiguous_inventory'
        else:
            by_axis={}
            for axis in ('recovery_current_as_recorded','examination_standing','depth','disposition','stratum','temporal_standing'):
                by_axis[axis]=dict(con.execute(f'SELECT {axis},COUNT(*) FROM ledger GROUP BY {axis}'))
            strata={r['stratum']:{'declared':r['declared'],'recorded':r['recorded'],'contested':r['contested']} for r in con.execute("SELECT stratum,COUNT(*) declared,SUM(examination_standing='recorded') recorded,SUM(examination_standing='contested') contested FROM ledger GROUP BY stratum")}
            n=con.execute("SELECT COUNT(*) FROM ledger WHERE examination_standing='recorded'").fetchone()[0]
            events=con.execute('SELECT COALESCE(SUM(distinct_recorded_examination_events),0) FROM ledger').fetchone()[0]
            if d==0: ps='undefined_empty_inventory'
            else:
                fraction={'numerator':n,'denominator':d}
                if deriv=='examination_derived': ps='withheld_circular_denominator'
                elif deriv=='unspecified': ps='withheld_unspecified_derivation'
                else:
                    ps='declared_inventory_only'
                    pct=str((Decimal(n)*100/d).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
        # Independently identify the same issue categories, not infer underlying absence.
        issues=[]
        for r in con.execute('SELECT id FROM inventory GROUP BY id HAVING COUNT(*)>1 ORDER BY MIN(position)'):
            issues.append('duplicate_inventory_id:'+r[0])
        for r in con.execute('SELECT coordinate FROM inventory GROUP BY coordinate HAVING COUNT(*)>1 ORDER BY MIN(position)'):
            ids=list(dict.fromkeys(q[0] for q in con.execute('SELECT id FROM inventory WHERE coordinate=? ORDER BY position',(r[0],))))
            issues.append('duplicate_inventory_coordinate:'+','.join(ids))
        if ambiguities: issues.append('denominator_ambiguous')
        for r in bindings:
            if r['standing'] not in ('matched','ambiguous_inventory_binding'): issues.append(('duplicate_exact_record' if r['standing']=='duplicate_exact' else r['standing'])+':'+str(r['position']))
        if d is not None:
            for r in con.execute('SELECT id,event FROM events WHERE variants>1 ORDER BY id,event'):
                issues.append('conflicting_examination_event:'+r['id']+'/'+r['event'])
            if d==0: issues.append('empty_inventory')
            elif deriv=='examination_derived': issues.append('circular_denominator_as_supplied')
            elif deriv=='unspecified': issues.append('inventory_derivation_unspecified')
        qualification={k:inv[k] for k in ('inventory_id','unit','scope','derivation_as_supplied','derivation_basis_as_supplied','completeness_as_supplied')}
        qualification.update(basis_standing='ambiguous_inventory' if d is None else 'empty_inventory' if d==0 else {'independently_supplied':'independent_as_supplied_not_authenticated','examination_derived':'circular_as_supplied','unspecified':'derivation_unspecified'}[deriv],raw_inventory_rows=len(inv['items']),denominator=d,inventory_independence_authenticated=False,source_universe_completeness_established=False,ambiguous_occurrence_ids=ambiguities)
        return {'audit_id':x['audit_id'],'as_of':x['as_of'],'input_as_supplied':x,'denominator_qualification':qualification,'record_bindings':bindings,'occurrence_findings':rows,
            'summary':{'axis_counts':by_axis,'by_stratum':strata,'recorded_distinct_occurrences':n,'recorded_distinct_examination_events':events,'recorded_fraction':fraction,'bounded_coverage_percent':pct,'percent_standing':ps},'issues':issues}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    inputs=json.loads((ROOT/'frozen/cases.json').read_text(encoding='utf-8'))['cases']
    readings=[audit(x) for c in inputs for x in c['arrangements']]
    with a.output.open('xb') as f:f.write((json.dumps({'standing':'ordinary relational ledger; same frozen inputs, no expected receipt loaded, no independent reviewer or human time measurement','sqlite_version':sqlite3.sqlite_version,'readings':readings},ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    print('Ledger reconciled',len(readings),'arrangements')
if __name__=='__main__':main()
