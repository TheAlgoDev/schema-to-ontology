"""Map two synthetic CSV schemas; validate the graph and an intentional defect."""
from pathlib import Path
import csv
import json
from urllib.parse import quote
from rdflib import Graph, Namespace, Literal, RDF, URIRef
from pyshacl import validate

ROOT = Path(__file__).resolve().parent
EX = Namespace('https://example.org/evidence/')
PROV = Namespace('http://www.w3.org/ns/prov#')

def main():
    rules = json.loads((ROOT / 'mapping.json').read_text())
    with (ROOT / 'records.csv').open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        if not {'source','record_id','asset_id','site_code','status'} <= set(reader.fieldnames or []):
            raise ValueError('CSV is missing required mapping columns.')
        rows = list(reader)
    if not rows:
        raise ValueError('CSV must contain source records.')
    graph = Graph().parse(ROOT / 'ontology.ttl')
    rejected, accepted, seen = [], [], set()
    for row in rows:
        source, record_id, asset_id = row['source'], row['record_id'], row['asset_id']
        key = (source, record_id)
        if key in seen:
            raise ValueError(f'Duplicate source record: {key}')
        seen.add(key)
        site = rules['sites'].get(source, {}).get(row['site_code'])
        status = rules['statuses'].get(source, {}).get(row['status'])
        reason = 'missing identifier' if not asset_id.strip() or not record_id.strip() else 'unmapped site or status' if not site or not status else ''
        if reason:
            rejected.append({'source':source,'record_id':record_id,'reason':reason})
            continue
        asset = EX['asset/' + quote(asset_id, safe='')]
        record = EX['record/' + quote(source, safe='') + '/' + quote(record_id, safe='')]
        site_iri = EX['site/' + site]
        for triple in [(asset,RDF.type,EX.Equipment), (asset,EX.assetId,Literal(asset_id)),
                       (asset,EX.locatedAt,site_iri), (site_iri,RDF.type,EX.Site),
                       (asset,EX.status,EX[status]), (record,RDF.type,EX.AssetRecord),
                       (asset,PROV.wasDerivedFrom,record)]:
            graph.add(triple)
        accepted.append({'source':source,'record_id':record_id,'asset_id':asset_id,'site':site,'status':status})
    shapes = Graph().parse(ROOT / 'shapes.ttl')
    conforms, _, report = validate(graph, shacl_graph=shapes, inference='none')
    if not conforms:
        raise AssertionError('Mapped graph failed SHACL: ' + report)
    results = [{'asset_id':str(r.assetId),'site':str(r.site).rsplit('/',1)[-1]} for r in graph.query((ROOT / 'operational-assets.rq').read_text())]
    expected = [{'asset_id':'A-100','site':'north'},{'asset_id':'A-300','site':'south'}]
    if results != expected or len(accepted) != 4 or len(rejected) != 2:
        raise AssertionError('Fixture counts or operational-asset results changed.')
    broken = Graph()
    for triple in graph:
        broken.add(triple)
    broken.remove((EX['asset/A-100'], EX.locatedAt, None))
    broken_conforms, broken_report, broken_text = validate(broken, shacl_graph=shapes, inference='none')
    if broken_conforms:
        raise AssertionError('Missing-site negative control was not rejected.')
    out = ROOT / 'actual'
    out.mkdir(exist_ok=True)
    graph.serialize(out / 'mapped.ttl', format='turtle')
    (out / 'validation.txt').write_text(report + '\nNEGATIVE CONTROL: removed A-100 site\n' + broken_text)
    for name, value in [('rejected.json',rejected),('accepted.json',accepted),('query-results.json',results)]:
        (out / name).write_text(json.dumps(value, indent=2) + '\n')
    summary = {'input_rows':len(rows),'accepted_rows':len(accepted),'quarantined_rows':len(rejected),
               'distinct_assets':len(set(graph.subjects(RDF.type,EX.Equipment))),
               'operational_assets':len(results),'mapped_graph_conforms':bool(conforms),
               'missing_site_conforms':bool(broken_conforms)}
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary))

if __name__ == '__main__':
    main()
