from typing import Any
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError
import boto3


class AgentcoreProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            # validate AWS credentials is correct or not
            # session = boto3.Session(aws_access_key_id=credentials["aws_access_key_id"], aws_secret_access_key=credentials["aws_secret_access_key"], region_name=credentials["aws_region"])
            # control_client = boto3.client("bedrock-agentcore-control")
            # data_client = boto3.client('bedrock-agentcore')
            pass
        except Exception as e:
            raise ToolProviderCredentialValidationError(str(e))
