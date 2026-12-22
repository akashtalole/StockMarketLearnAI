import reflex as rx

config = rx.Config(
    app_name="analyst_studio",
    telemetry_enabled=False,
    plugins=[
        rx.plugins.RadixThemesPlugin(
            theme=rx.theme(appearance="dark", accent_color="blue", gray_color="gray", radius="small", panel_background="solid"),
        ),
    ],
    disable_plugins=[rx.plugins.SitemapPlugin],
)
