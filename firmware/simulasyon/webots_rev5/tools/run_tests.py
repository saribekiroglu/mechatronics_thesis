"""Runs real Webots processes; results are checked from observer logs."""
import argparse,csv,json,os,subprocess,sys,time,py_compile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'controllers'))
from common import force_model,turn_fits

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--webots',default=r'D:\Webots\msys64\ucrt64\bin\webots.exe')
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    for f in ROOT.rglob('*.py'):
        if '__pycache__' not in str(f): py_compile.compile(str(f),doraise=True)
    for m,tau,mu in [(10,1.465708,.459345),(12,1.693344,.433709),(12.14,1.709278,.432261),(13,1.807162,.424110)]:
        p=force_model(m)
        assert abs(p['selection_torque']-tau)<.005 and abs(p['mu_required']-mu)<.0005
    assert turn_fits(0,0,0,1)
    assert not turn_fits(2.1,2.1,0,1)
    cases=[('ges_rev5_15deg_12_14kg','nominal','TAMAMLANDI'),
      ('test_tirmanma_10kg','straight_10','TAMAMLANDI'),
      ('test_tirmanma_12kg','straight_12','TAMAMLANDI'),
      ('test_tirmanma_12_14kg','straight_12_14','TAMAMLANDI'),
      ('test_tirmanma_13kg','straight_13','TAMAMLANDI'),
      ('test_kenar_durusu','edge','ACIL_DURUS'),
      ('test_acil_durus','estop','ACIL_DURUS'),
      ('test_pompa_iletisim','link_loss','ACIL_DURUS'),
      ('test_islak_yuzey','wet_diagnostic',None),
      ('deneysel_fizik_rota_12_14kg','physics_route_diagnostic',None)]
    (ROOT/'logs').mkdir(exist_ok=True)  # logs/ repoda tutulmaz
    report=[]
    for idx,(world,tag,expected) in enumerate(cases):
        env=os.environ.copy(); env.update(GES_TEST_RUN='1',GES_RUN_TAG=tag,GES_NO_SCREENSHOT='0' if args.preview and idx==0 else '1')
        cmd=[args.webots,'--port='+str(1251+idx),'--batch','--minimize','--stdout','--stderr','--mode=fast']
        if not (args.preview and idx==0): cmd+=['--no-rendering']
        cmd+=[str(ROOT/'worlds'/(world+'.wbt'))]
        console=ROOT/'logs'/(tag+'_webots.log')
        with console.open('w',encoding='utf-8') as f:
            result=subprocess.run(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=120)
        if result.returncode: raise RuntimeError(f'{tag}: Webots exit {result.returncode}; see {console}')
        summary_path=ROOT/'logs'/(tag+'_summary.json')
        summary=json.loads(summary_path.read_text(encoding='utf-8'))
        assert 'observer_error' not in summary,summary
        assert not summary['negative_command'],summary
        assert not summary['outside_panel'],summary
        if expected: assert summary['last_state']==expected,summary
        if tag=='nominal':
            assert {'YATAY_TEMIZLIK','UST_SATIRA_GECIS','YAY_DONUS'}.issubset(summary['states_seen'])
            rows=list(csv.DictReader((ROOT/'logs'/(tag+'.csv')).open(encoding='utf-8')))
            assert any(r['valve']=='1' and r['brush']=='1' for r in rows)
            assert all(r['valve']=='0' for r in rows if r['state'] in ['YAY_DONUS','UST_SATIRA_GECIS','ACIL_DURUS'])
            assert summary['max_estimation_error_m']<.03,summary
        if tag.startswith('straight_'): assert summary['u_end_m']>-.85,summary
        if tag=='edge': assert summary['last_reason']=='EDGE_PANEL_LOST',summary
        if tag=='estop':
            assert summary['last_reason']=='E_STOP_INJECTED',summary
            assert summary['command_zero_s']-summary['estop_injected_s']<=.1,summary
        if tag=='link_loss': assert summary['last_reason']=='PUMP_ACK_TIMEOUT',summary
        status='PASS' if expected else 'DIAGNOSTIC_NOT_A_VALIDATION'
        report.append({'world':world,'status':status,'summary':summary})
        print(f'{status}: {world} -> {summary["last_state"]} / {summary["last_reason"]}',flush=True)
    (ROOT/'logs'/'TEST_SONUCLARI.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print('8 acceptance tests passed; 2 experimental physics cases recorded separately.',flush=True)
if __name__=='__main__': main()
