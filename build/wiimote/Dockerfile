FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates git python3 patch build-essential cmake pkg-config \
    libasound2-dev libpulse-dev libudev-dev libdbus-1-dev libwayland-dev \
    wayland-protocols libxkbcommon-dev libx11-dev libxext-dev libxrandr-dev \
    libxcursor-dev libxi-dev libxfixes-dev libxss-dev libxinerama-dev \
    libgl1-mesa-dev libegl1-mesa-dev libdrm-dev libgbm-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /work
COPY build/wiimote/build.py /work/build.py
COPY payload/extras/wiimote/src/wiimote-ir5.c /work/wiimote-ir5.c
RUN python3 /work/build.py
CMD ["sh", "-c", "cp /work/output/libSDL3.so.0 /work/output/libwiimote-ir5.so /out/"]
