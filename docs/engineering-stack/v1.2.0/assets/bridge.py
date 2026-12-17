"""Optional MCP stdio adapter; install official MCP Python SDK in isolated environment."""
from mcp.server.fastmcp import FastMCP
from kernel import beam_udl
mcp = FastMCP("nexus-aec-reference")
@mcp.tool()
def reference_beam_udl(L_mm: float, q_N_per_mm: float, E_MPa: float, I_mm4: float) -> dict:
    """Analytic simply-supported beam; positive downward UDL, N-mm-MPa; not a design check."""
    return beam_udl(L_mm, q_N_per_mm, E_MPa, I_mm4)
if __name__ == "__main__":
    mcp.run(transport="stdio")
