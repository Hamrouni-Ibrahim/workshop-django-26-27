"""Client A2A : découvre l'agent Bibliothécaire puis lui confie des tâches."""

import asyncio

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_data_parts, get_message_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState


async def envoyer(client, texte, tache=None):
    message = new_text_message(texte, role=Role.ROLE_USER)
    if tache:
        message.task_id = tache.id
        message.context_id = tache.context_id
    async for reponse in client.send_message(
        SendMessageRequest(message=message)
    ):
        tache = reponse.task
    print(f"> {texte}")
    etat = TaskState.Name(tache.status.state)
    print(
        f"  état : {etat} "
        f"— {get_message_text(tache.status.message)}"
    )
    for artefact in tache.artifacts:
        print(f"  résultat : {get_data_parts(artefact.parts)[0]}")
    return tache


async def main():
    async with httpx.AsyncClient() as http:
        carte = await A2ACardResolver(
            http,
            "http://127.0.0.1:9001",
        ).get_agent_card()
    print("Agent :", carte.name, [skill.id for skill in carte.skills])

    client = await create_client(
        carte,
        client_config=ClientConfig(streaming=False),
    )

    await envoyer(client, "cherche prince")
    tache = await envoyer(client, "emprunte LIV-001")
    await envoyer(client, "oui", tache)
    await client.close()


asyncio.run(main())
