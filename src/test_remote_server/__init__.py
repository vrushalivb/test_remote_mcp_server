# How to create a basic remote server
from fastmcp import FastMCP
import random
import json

# create the fastMCP server instance
mcp = FastMCP("simple calculator server")

# create Tool - Add 2 numbers
@mcp.tool()
def add(a:int, b:int) -> int:
    """Add two numbers together.
    
    Args:
        a: first number
        b: second number
    
    Returns:
        The sum of a and b
    """

    return a+b

# Tool - Generate a random number
@mcp.tool()
def random_number(min_val: int = 1, max_val: int = 100) -> int:
    """Generate a random number within a range.
    
    Args:
        min_val: Minimum value(default: 1)
        max_val: maximum value(default: 100)
        
    Returns:
        A random integer between min_val and max_val
    """

    return random.randint(min_val, max_val)

# Resourse: server information
@mcp.resource("info://server")
def server_info() -> str:
    """Get information about this server."""
    info={
        "name": "simple Calculator server",
        "version": "1.0.0",
        "description": "Abasic MCP server with math tools",
        "tools": ["add", "random_number"],
        "autor": "vrushali"
    }
    return json.dumps(info, indent=2)

# start the server
# host = 0.0.0.0. - ready to take an IP address requests
# transport is streamable HTTP
if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)