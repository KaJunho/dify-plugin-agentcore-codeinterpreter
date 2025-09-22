from collections.abc import Generator
from typing import Any
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
import boto3

import json

class AgentcoreCodeInterpreterTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        action_type = tool_parameters["action_type"]

        if action_type == "init_session": 
            sess_name = tool_parameters["session_name"]
            result = self.init_session(sess_name)
        elif action_type == "exec_code":
            session_id = tool_parameters["session_id"]
            lang = tool_parameters["language"]
            code = tool_parameters["code"]
            result = self.exec_code(session_id, lang, code)
        elif action_type == "stop_session":
            session_id = tool_parameters["session_id"]
            result = self.stop_session(session_id)
        elif action_type == "exec_command":
            session_id = tool_parameters["session_id"]
            command = tool_parameters["command"]
            result = self.exec_command(session_id, command)
        elif action_type == "write_file":
            session_id = tool_parameters["session_id"]
            file_path = tool_parameters["file_path"]
            file_content = tool_parameters["file_content"]
            result = self.write_file(session_id, file_path, file_content)
        elif action_type == "read_file":
            session_id = tool_parameters["session_id"]
            file_path = tool_parameters["file_path"]
            result = self.read_file(session_id, file_path)
        else:
            result = {}
        
        yield self.create_json_message(result)


    def init_session(self, sess_name):
        ak = self.runtime.credentials["aws_access_key_id"]
        sk = self.runtime.credentials["aws_secret_access_key"]
        region = self.runtime.credentials["aws_region"]
        ci_id = self.runtime.credentials["code_interpreter_id"]
        error_msg = ""
        
        try:
            if not ak or sk or region:
                data_client = boto3.client('bedrock-agentcore')
            else:
                data_client = boto3.client("bedrock-agentcore", aws_access_key_id=ak, aws_secret_access_key=sk, region_name=region)
            response = data_client.start_code_interpreter_session(codeInterpreterIdentifier=ci_id, name=sess_name, sessionTimeoutSeconds=900)
            session_id = response['sessionId']
        except Exception as e:
            error_msg = str(e)
        
        if error_msg:
            result = {"status": "error", "reason": str(error_msg)}
        else:
            result = {"status": "success", "result": {"session_id": session_id}}
        
        return result


    def stop_session(self, session_id):
        ak = self.runtime.credentials["aws_access_key_id"]
        sk = self.runtime.credentials["aws_secret_access_key"]
        region = self.runtime.credentials["aws_region"]
        ci_id = self.runtime.credentials["code_interpreter_id"]
        error_msg = ""
        
        try:
            if not ak or sk or region:
                data_client = boto3.client('bedrock-agentcore')
            else:
                data_client = boto3.client("bedrock-agentcore", aws_access_key_id=ak, aws_secret_access_key=sk, region_name=region)
            response = data_client.stop_code_interpreter_session(codeInterpreterIdentifier=ci_id, sessionId=session_id)
        except Exception as e:
            error_msg = str(e)
        
        if error_msg:
            result = {"status": "error", "reason": str(error_msg)}
        else:
            result = {"status": "success", "result": f"session {response["sessionId"]} of {response["codeInterpreterIdentifier"]} has been terminated."}
        
        return result


    def exec_code(self, session_id, lang, code):
        ak = self.runtime.credentials["aws_access_key_id"]
        sk = self.runtime.credentials["aws_secret_access_key"]
        region = self.runtime.credentials["aws_region"]
        ci_id = self.runtime.credentials["code_interpreter_id"]
        error_msg = ""

        try:
            if not ak or sk or region:
                data_client = boto3.client('bedrock-agentcore')
            else:
                data_client = boto3.client("bedrock-agentcore", aws_access_key_id=ak, aws_secret_access_key=sk, region_name=region)
            
            arguments = {
                "language": lang,
                "code": code
            }
            response = data_client.invoke_code_interpreter(
            **{
                "codeInterpreterIdentifier": ci_id,
                "name": "executeCode",
                "sessionId": session_id,
                "arguments": arguments
            })

        except Exception as e:
            error_msg = str(e)
        
        if error_msg:
            result = {"status": "error", "reason": str(error_msg)}
        else:
            result = {"status": "success", "result": self.get_tool_result(response)}
        
        return result


    def exec_command(self, session_id, command):
        ak = self.runtime.credentials["aws_access_key_id"]
        sk = self.runtime.credentials["aws_secret_access_key"]
        region = self.runtime.credentials["aws_region"]
        ci_id = self.runtime.credentials["code_interpreter_id"]
        error_msg = ""
        
        try:
            if not ak or sk or region:
                data_client = boto3.client('bedrock-agentcore')
            else:
                data_client = boto3.client("bedrock-agentcore", aws_access_key_id=ak, aws_secret_access_key=sk, region_name=region)

            arguments = {
                "command": command
            }
            response = data_client.invoke_code_interpreter(
            **{
                "codeInterpreterIdentifier": ci_id,
                "name": "executeCommand",
                "sessionId": session_id,
                "arguments": arguments
            })
        except Exception as e:
            error_msg = str(e)
        
        if error_msg:
            result = {"status": "error", "reason": str(error_msg)}
        else:
            result = {"status": "success", "result": self.get_tool_result(response)}
        
        return result


    def write_file(self, session_id, path, text):
        ak = self.runtime.credentials["aws_access_key_id"]
        sk = self.runtime.credentials["aws_secret_access_key"]
        region = self.runtime.credentials["aws_region"]
        ci_id = self.runtime.credentials["code_interpreter_id"]
        error_msg = ""
        
        try:
            if not ak or sk or region:
                data_client = boto3.client('bedrock-agentcore')
            else:
                data_client = boto3.client("bedrock-agentcore", aws_access_key_id=ak, aws_secret_access_key=sk, region_name=region)

            arguments = {
                "content": [
                    {
                        "path": path,
                        "text": text
                    }
                ]
            }
            response = data_client.invoke_code_interpreter(
            **{
                "codeInterpreterIdentifier": ci_id,
                "name": "writeFiles",
                "sessionId": session_id,
                "arguments": arguments
            })
        except Exception as e:
            error_msg = str(e)
        
        if error_msg:
            result = {"status": "error", "reason": str(error_msg)}
        else:
            result = {"status": "success", "result": self.get_tool_result(response)}
        
        return result 


    def read_file(self, session_id, path):
        ak = self.runtime.credentials["aws_access_key_id"]
        sk = self.runtime.credentials["aws_secret_access_key"]
        region = self.runtime.credentials["aws_region"]
        ci_id = self.runtime.credentials["code_interpreter_id"]
        error_msg = ""
        
        try:
            if not ak or sk or region:
                data_client = boto3.client('bedrock-agentcore')
            else:
                data_client = boto3.client("bedrock-agentcore", aws_access_key_id=ak, aws_secret_access_key=sk, region_name=region)

            arguments = {
                "paths": [path]
            }
            response = data_client.invoke_code_interpreter(
            **{
                "codeInterpreterIdentifier": ci_id,
                "name": "readFiles",
                "sessionId": session_id,
                "arguments": arguments
            })
        except Exception as e:
            error_msg = str(e)
        
        if error_msg:
            result = {"status": "error", "reason": str(error_msg)}
        else:
            result = {"status": "success", "result": self.get_tool_result(response)}
        
        return result 


    def get_tool_result(self, response):
        try:
            if "stream" in response:
                event_stream = response["stream"]
                for event in event_stream:
                    if "result" in event:
                        result = event["result"]
                        return str(result)
        except Exception as e:
            return f"tool result error: {e}"