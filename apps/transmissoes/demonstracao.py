ESPECTADORES_DEMO = (
    "demo_espectador",
    "demo_assinante",
    *(f"demo_espectador_{numero:02}" for numero in range(1, 61)),
)

CANAIS_DEMO = (
    "Canal de demonstração",
    "Arena de jogos",
    "Código ao vivo",
    "Palco musical",
    "Ciência em conversa",
    "Cozinha da comunidade",
)

STREAMERS_DEMO = (
    "demo_streamer",
    *(f"demo_streamer_{numero:02}" for numero in range(2, 7)),
)
