from fastmcp import FastMCP

mcp = FastMCP("Math Demo")


@mcp.tool
def add(a: int, b: int) -> int:
    """计算两个整数之和。"""
    return a + b


@mcp.tool
def multiply(a: int, b: int) -> int:
    """计算两个整数的乘积。"""
    return a * b


if __name__ == "__main__":
    mcp.run(transport="stdio", show_banner=False)
