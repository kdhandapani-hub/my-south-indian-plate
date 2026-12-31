"""Explicit LangSmith hierarchy. UI requests get metadata-only traces.

Only the internal evaluation CLI opts into full content for source-derived cases.
No automatic instrumentation captures configuration/client objects or secrets.
"""
from contextlib import contextmanager
from uuid import uuid4
import time
import warnings

ENDPOINTS={'https://api.smith.langchain.com','https://eu.api.smith.langchain.com'}


class Trace:
    def __init__(self,settings,request,case_id=None,capture_content=False):
        self.id=str(uuid4());self.client=None;self.root=None;self.errors=[]
        self.model=settings.model
        self.capture_content=capture_content
        self.enabled=settings.tracing and bool(settings.langsmith_key)
        if not self.enabled: return
        if settings.endpoint.rstrip('/') not in ENDPOINTS:
            self.errors.append('unsupported_langsmith_endpoint');return
        try:
            from langsmith import Client
            from langsmith.run_trees import RunTree
            self.client=Client(api_key=settings.langsmith_key,api_url=settings.endpoint,
                workspace_id=settings.workspace or None,auto_batch_tracing=True,
                timeout_ms=10000,omit_traced_runtime_info=True,
                tracing_error_callback=lambda _:self.errors.append('langsmith_delivery_error'))
            self.root=RunTree(id=self.id,name='south-indian-plate-agent',run_type='chain',
                inputs=request if capture_content else {'content':'omitted'},
                project_name=settings.project,ls_client=self.client,
                extra={'metadata':{'case_id':case_id,'prompt_version':'meal-tools-v0.2',
                                  'agent_version':'agent-v0.2','dataset_version':'anchors-v0.1',
                                  'model':settings.model,'content_capture':'source_pilot' if capture_content else 'omitted'}},
                tags=['week4','source-pilot' if capture_content else 'content-omitted'])
            self.root.post()
        except Exception:
            self.root=None;self.errors.append('langsmith_setup_failed')

    @contextmanager
    def span(self,name,kind,inputs):
        state={'outputs':{}}
        child=None
        if self.root:
            try:
                child=self.root.create_child(name,run_type=kind,inputs=inputs if self.capture_content else {'content':'omitted'},
                    extra={'metadata':{'ls_provider':'fireworks','ls_model_name':self.model}} if kind=='llm' else {})
                child.post()
            except Exception:
                self.errors.append('langsmith_span_start_failed');child=None
        try:
            yield state
        except Exception:
            state['error']='step_failed'
            raise
        finally:
            if child:
                try:
                    outputs=state['outputs'] if self.capture_content else {'content':'omitted'}
                    # Numeric usage and step outcome may be retained without meal content.
                    if not self.capture_content and 'usage_metadata' in state['outputs']:
                        outputs['usage_metadata']=state['outputs']['usage_metadata']
                    child.end(outputs=outputs,error=state.get('error'))
                    child.patch()
                except Exception:
                    self.errors.append('langsmith_span_end_failed')

    def end(self,output,error=None):
        if self.root:
            try:
                self.root.end(outputs=output if self.capture_content else {'action':output['action'],'agent_status':output['agent']['status']},error=error)
                self.root.patch()
            except Exception:
                self.errors.append('langsmith_root_end_failed')

    def status(self):
        return {'run_id':self.id,'enabled':self.enabled,'submitted':self.root is not None,
                'verified':False,'errors':list(self.errors)}

    def verify(self):
        if not self.root or not self.client: return self.status()
        try:
            self.client.flush(timeout=15)
            # Newly submitted batches can take a moment to become readable.
            expected_children=len(self.root.child_runs)
            for attempt in range(7):
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter('ignore',DeprecationWarning)
                        run=self.client.read_run(self.id,load_child_runs=True)
                    if run.end_time is not None and len(run.child_runs or [])>=expected_children and all(c.end_time is not None for c in (run.child_runs or [])): break
                except Exception:
                    if attempt==6: raise
                time.sleep(min(0.5*(attempt+1),2))
            children=run.child_runs or []
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',DeprecationWarning)
                url=self.client.get_run_url(run=run)
            return {**self.status(),'verified':run.end_time is not None and len(children)>=expected_children and all(c.end_time is not None for c in children),
                    'url':url,
                    'child_count':len(children),
                    'model_spans':sum(c.run_type=='llm' for c in children),
                    'tool_spans':sum(c.run_type=='tool' for c in children),
                    'root_error':run.error}
        except Exception:
            return {**self.status(),'errors':self.errors+['langsmith_readback_failed']}
