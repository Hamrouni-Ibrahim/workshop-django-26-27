"""Serveur MCP minimal utilise par l'agent Bibliothecaire."""

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError


mcp = MCPServer(
    name="bibliotheque_simple",
    version="1.0.0",
)


livres = {
    "LIV-001": {
        "code": "LIV-001",
        "disponible": True,
        "titre": "Le Petit Prince",
        "auteur": "Saint-Exupery",
    },
    "LIV-002": {
        "code": "LIV-002",
        "disponible": False,
        "titre": "L'Etranger",
        "auteur": "Albert Camus",
    },
    "LIV-003": {
        "code": "LIV-003",
        "disponible": True,
        "titre": "Les Justes",
        "auteur": "Albert Camus",
    },
}


@mcp.tool(
    name="rechercher_livres",
    description="Recherche les livres dont le titre ou l'auteur contient le texte.",
    structured_output=True,
)
async def rechercher_livres(texte: str) -> dict:
    texte_normalise = texte.strip().lower()
    resultats = [
        livre.copy()
        for livre in livres.values()
        if texte_normalise in livre["titre"].lower()
        or texte_normalise in livre["auteur"].lower()
    ]
    return {"result": resultats}


@mcp.tool(
    name="emprunter_livre",
    description="Emprunte un livre si son code existe et s'il est disponible.",
    structured_output=True,
)
async def emprunter_livre(code: str) -> dict:
    code_normalise = code.strip().upper()
    livre = livres.get(code_normalise)
    if livre is None:
        raise ToolError(f"Livre {code_normalise} introuvable.")
    if not livre["disponible"]:
        raise ToolError(f"Livre {code_normalise} deja emprunte.")
    livre["disponible"] = False
    return livre.copy()
