
import os
from dotenv import load_dotenv

load_dotenv()

def get_env_variable(var_name: str, default=None):
	value = os.getenv(var_name, default)
	if value is None:
		raise EnvironmentError(f"Environment variable '{var_name}' not set.")
	return value

HUGGINGFACEHUB_API_TOKEN = get_env_variable("HUGGINGFACEHUB_API_TOKEN", "")

