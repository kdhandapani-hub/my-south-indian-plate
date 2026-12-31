"""Minimal Fireworks transport. No retries, SDK auto-tracing, or secret logging."""
import json
import urllib.error
import urllib.request

ENDPOINT='https://api.fireworks.ai/inference/v1/chat/completions'


class ModelError(RuntimeError):
    pass


class Fireworks:
    def __init__(self,settings):
        self.settings=settings

    def complete(self,messages,tools,timeout=20):
        if not self.settings.fireworks_key:
            raise ModelError('fireworks_key_missing')
        body={'model':self.settings.model,'messages':messages,'tools':tools,
              'tool_choice':({'type':'function','function':{'name':tools[0]['function']['name']}} if len(tools)==1 else 'required'),
              'temperature':0,'max_tokens':1500,'stream':False}
        if 'gpt-oss' in self.settings.model:
            body['reasoning_effort']='low'
        request=urllib.request.Request(ENDPOINT,data=json.dumps(body,allow_nan=False).encode(),
            headers={'Authorization':'Bearer '+self.settings.fireworks_key,'Content-Type':'application/json'},method='POST')
        try:
            with urllib.request.urlopen(request,timeout=timeout) as response:
                data=json.loads(response.read(200000))
            choice=data['choices'][0]
            if choice.get('finish_reason')=='length': raise ModelError('model_output_truncated')
            message=choice['message']
            if not isinstance(message,dict): raise ModelError('model_response_invalid')
            # Keep exactly the supported chat/tool fields, not provider-specific internals.
            message={k:message[k] for k in ['role','content','tool_calls'] if k in message}
            message['role']='assistant'
            usage=data.get('usage') or {}
            return {'message':message,'usage':{k:usage.get(k) for k in ['prompt_tokens','completion_tokens','total_tokens']}}
        except urllib.error.HTTPError as error:
            # Never include raw request headers, provider error bodies, or credentials.
            raise ModelError(f'fireworks_http_{error.code}') from None
        except (urllib.error.URLError,TimeoutError,OSError):
            raise ModelError('fireworks_connection_failed') from None
        except (KeyError,ValueError,TypeError,IndexError):
            raise ModelError('model_response_invalid') from None
