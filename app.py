import argparse,json
def evaluate(age,restore,rpo,rto):
    if min(age,restore,rpo,rto)<0:raise ValueError('Hours cannot be negative')
    return {'rpo_met':age<=rpo,'rto_met':restore<=rto,'data_loss_window_hours':age,'rpo_gap_hours':max(0,age-rpo),'rto_gap_hours':max(0,restore-rto)}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['backup-age','restore-hours','rpo','rto']:p.add_argument('--'+name,type=float,required=True)
    a=p.parse_args();print(json.dumps(evaluate(a.backup_age,a.restore_hours,a.rpo,a.rto),indent=2))
