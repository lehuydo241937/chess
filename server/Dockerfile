# The Chess War server: Godot without a window, and the rules of the game.
FROM debian:bookworm-slim AS godot
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl unzip && rm -rf /var/lib/apt/lists/*
ARG GODOT=4.6-stable
WORKDIR /get
RUN curl -fsSLO "https://github.com/godotengine/godot/releases/download/${GODOT}/Godot_v${GODOT}_linux.x86_64.zip" \
 && curl -fsSL "https://github.com/godotengine/godot/releases/download/${GODOT}/SHA512-SUMS.txt" | grep "Godot_v${GODOT}_linux.x86_64.zip$" | sha512sum -c - \
 && unzip -q "Godot_v${GODOT}_linux.x86_64.zip" && mv "Godot_v${GODOT}_linux.x86_64" /godot

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends libfontconfig1 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home player
COPY --from=godot /godot /usr/local/bin/godot
COPY --chown=player app /app
USER player
# Once, so that Godot knows the classes.
RUN godot --headless --path /app --import
EXPOSE 8798
CMD ["godot", "--headless", "--path", "/app", "-s", "serve.gd"]
