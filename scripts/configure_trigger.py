"""Configure only Racecraft's manual GitHub-source Cloud Build trigger.

Clones the public repository inside the build. No GitHub app installation or
GitHub credential is needed. The existing GCP build identity is reused.
"""
import json,subprocess,tempfile
from pathlib import Path
PROJECT='ieor-4570-f26-ap4839'
ROOT=Path(__file__).resolve().parents[1]
def main():
    config={'name':'racecraft-deploy','description':'Test and deploy Racecraft from its public GitHub repository',
            'serviceAccount':f'projects/{PROJECT}/serviceAccounts/1027747864849-compute@developer.gserviceaccount.com',
            'build':json.loads((ROOT/'cloudbuild-github.json').read_text())}
    previous=subprocess.run(['gcloud','builds','triggers','describe','racecraft-deploy',f'--project={PROJECT}','--format=json'],capture_output=True,text=True)
    if previous.returncode==0:config['id']=json.loads(previous.stdout)['id']
    with tempfile.NamedTemporaryFile(mode='w',suffix='.json') as tmp:
        json.dump(config,tmp);tmp.flush()
        subprocess.run(['gcloud','builds','triggers','import',f'--project={PROJECT}',f'--source={tmp.name}','--quiet'],check=True)
    print('Run: gcloud builds triggers run racecraft-deploy --project='+PROJECT)
if __name__=='__main__':main()
