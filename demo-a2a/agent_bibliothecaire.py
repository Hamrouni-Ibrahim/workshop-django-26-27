"""Agent A2A « Bibliothécaire ».

Lancement : python agent_bibliothecaire.py
"""

import uvicorn
from mcp import Client
from starlette.applications import Starlette

from a2a.helpers import new_data_part, new_task_from_user_message, new_text_part
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill

from bibliotheque_simple import mcp as serveur_mcp


CARTE = AgentCard(
    name="Bibliothécaire",
    description="Cherche et emprunte des livres.",
    version="1.0.0",
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            protocol_version="1.0",
            url="http://127.0.0.1:9001/a2a",
        ),
    ],
    capabilities=AgentCapabilities(),
    default_input_modes=["text/plain"],
    default_output_modes=["application/json"],
    skills=[
        AgentSkill(
            id="recherche",
            name="Rechercher un livre",
            description="Exemple : cherche prince",
            tags=["livres"],
        ),
        AgentSkill(
            id="emprunt",
            name="Emprunter un livre",
            description="Exemple : emprunte LIV-001 (avec confirmation)",
            tags=["livres"],
        ),
    ],
)


class Bibliothecaire(AgentExecutor):
    def __init__(self):
        self.a_confirmer = {}

    async def execute(self, context, event_queue):
        if context.current_task is None:
            await event_queue.enqueue_event(
                new_task_from_user_message(context.message)
            )
        tache = TaskUpdater(
            event_queue,
            context.task_id,
            context.context_id,
        )
        texte = context.get_user_input().strip()

        async with Client(serveur_mcp) as mcp:
            if context.task_id in self.a_confirmer:
                code = self.a_confirmer.pop(context.task_id)
                if texte.lower() != "oui":
                    await tache.cancel(dire(tache, "Emprunt annule."))
                    return
                resultat = await mcp.call_tool(
                    "emprunter_livre",
                    {"code": code},
                )
                if resultat.is_error:
                    await tache.failed(
                        dire(tache, self._texte_erreur(resultat))
                    )
                    return
                await tache.add_artifact(
                    [new_data_part(resultat.structured_content)]
                )
                await tache.complete(dire(tache, f"{code} emprunte."))

            elif texte.lower().startswith("cherche "):
                resultat = await mcp.call_tool(
                    "rechercher_livres",
                    {"texte": texte[8:].strip()},
                )
                if resultat.is_error:
                    await tache.failed(
                        dire(tache, self._texte_erreur(resultat))
                    )
                    return
                await tache.add_artifact(
                    [new_data_part(resultat.structured_content)]
                )
                await tache.complete(dire(tache, "Recherche terminee."))

            elif texte.lower().startswith("emprunte "):
                code = texte[9:].strip().upper()
                if not code:
                    await tache.reject(
                        dire(tache, "Precisez le code du livre a emprunter.")
                    )
                    return
                self.a_confirmer[context.task_id] = code
                await tache.requires_input(
                    dire(
                        tache,
                        f"Confirmez-vous l'emprunt de {code} ? (oui/non)",
                    )
                )

            else:
                await tache.reject(
                    dire(tache, "Je sais : « cherche … » ou « emprunte … ».")
                )

    @staticmethod
    def _texte_erreur(resultat):
        contenu = getattr(resultat, "content", [])
        if contenu:
            return getattr(contenu[0], "text", "Erreur MCP.")
        return "Erreur MCP."

    async def cancel(self, context, event_queue):
        await TaskUpdater(
            event_queue,
            context.task_id,
            context.context_id,
        ).cancel()


def dire(tache, texte):
    return tache.new_agent_message(parts=[new_text_part(texte)])


gestionnaire = DefaultRequestHandler(
    agent_executor=Bibliothecaire(),
    task_store=InMemoryTaskStore(),
    agent_card=CARTE,
)

app = Starlette(
    routes=[
        *create_agent_card_routes(CARTE),
        *create_jsonrpc_routes(gestionnaire, rpc_url="/a2a"),
    ]
)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9001)
