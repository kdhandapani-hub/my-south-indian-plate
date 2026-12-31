"""Load a small literal local configuration; never execute shell expressions."""
from dataclasses import dataclass, field
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {'FIREWORKS_API_KEY','MEAL_MODEL','LANGSMITH_API_KEY','LANGSMITH_PROJECT',
           'LANGSMITH_ENDPOINT','LANGSMITH_WORKSPACE_ID','MEAL_TRACING_ENABLED'}


def local_values(path=None):
    values = {}
    path = Path(path) if path else ROOT/'.env.local'
    if path.exists():
        for line in path.read_text().splitlines():
            line=line.strip()
            if not line or line.startswith('#'): continue
            key,sep,value=line.partition('=')
            if not sep or key.strip() not in ALLOWED: continue
            value=value.strip()
            if len(value)>1 and value[0]==value[-1] and value[0] in "\"'": value=value[1:-1]
            values[key.strip()]=value
    values.update({k:os.environ[k] for k in ALLOWED if k in os.environ})
    return values


@dataclass(frozen=True)
class Settings:
    fireworks_key: str = field(default='',repr=False)
    model: str = 'accounts/fireworks/models/gpt-oss-120b'
    langsmith_key: str = field(default='',repr=False)
    project: str = 'south-indian-plate-week4'
    endpoint: str = 'https://api.smith.langchain.com'
    workspace: str = ''
    tracing: bool = False

    @classmethod
    def load(cls,path=None):
        v=local_values(path)
        return cls(fireworks_key=v.get('FIREWORKS_API_KEY',''),model=v.get('MEAL_MODEL') or cls.model,
                   langsmith_key=v.get('LANGSMITH_API_KEY',''),project=v.get('LANGSMITH_PROJECT') or cls.project,
                   endpoint=v.get('LANGSMITH_ENDPOINT') or cls.endpoint,workspace=v.get('LANGSMITH_WORKSPACE_ID',''),
                   tracing=v.get('MEAL_TRACING_ENABLED','false').lower()=='true')

    def status(self):
        return {'fireworks_configured':bool(self.fireworks_key),'model':self.model,
                'langsmith_configured':bool(self.langsmith_key),'tracing_enabled':self.tracing,
                'project':self.project}
