# SeLRoS (IROS 2024): checks of the released maps and scripts, without a display.
#
#   # 1. Table I from the released maps, and room_info_interpreter.py on the 30 maps (CPU)
#   docker build -t selros .
#   docker run --rm selros
#
#   # 2. Optional: 2D maps with run_get_2d_map.py in AI2-THOR (NVIDIA GPU with Vulkan; downloads 900 MB)
#   docker build --target simulator -t selros:simulator .
#   docker run --rm --gpus all -e NVIDIA_DRIVER_CAPABILITIES=all selros:simulator
#
# The default build skips the stage "simulator" (BuildKit, the standard builder since Docker 23).
FROM python:3.9-slim-bookworm AS base

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates libgl1 libglib2.0-0 \
 && rm -rf /var/lib/apt/lists/*

# Python packages are resolved as of the paper (March 2024).
RUN pip install --no-cache-dir uv==0.5.11
ENV UV_SYSTEM_PYTHON=1 UV_NO_CACHE=1 UV_HTTP_TIMEOUT=300 UV_EXCLUDE_NEWER=2024-03-20
RUN uv pip install opencv-python pillow "numpy<2"

RUN useradd -m thor
ENV HOME=/home/thor PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /opt/selros


FROM base AS simulator

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      curl git git-lfs libegl1 libgomp1 libvulkan1 libxcursor1 libxrandr2 libxinerama1 libxi6 libxext6 procps unzip \
 && rm -rf /var/lib/apt/lists/*

# "prior" calls git at every start; this lets it work for any user of the container (docker run --user).
RUN git config --system --add safe.directory '*'

# The scripts import ai2thor, prior, scipy and matplotlib, but not procthor. procthor is left out, because its
# dependency python-sat has to be compiled in the version of March 2024.
RUN uv pip install ai2thor prior scipy matplotlib \
 && mkdir -p /etc/vulkan/icd.d \
 && echo '{"file_format_version": "1.0.0", "ICD": {"library_path": "libEGL_nvidia.so.0", "api_version": "1.3"}}' \
      > /etc/vulkan/icd.d/nvidia_icd.json

# AI2-THOR simulator of ai2thor 5.0.0 (836 MB), headless Vulkan build, placed where the package looks for it.
# If the download is slow: THOR_URL can point to another place that has the same file (the hash is checked).
ARG THOR_BUILD=thor-CloudRendering-f0825767cd50d69f666c7f282e54abfe58f1e917
ARG THOR_SHA256=1fd5f998644a6dd522a4cf6604c05360a75a5c27f450a7486c20e52dc2b67bb9
ARG THOR_URL=https://s3-us-west-2.amazonaws.com/ai2-thor-public/builds
USER thor
RUN mkdir -p ~/.ai2thor/releases ~/.ai2thor/tmp && cd ~/.ai2thor/tmp \
 && curl -fsSL --retry 20 --retry-all-errors -C - -o b.zip "${THOR_URL}/${THOR_BUILD}.zip" \
 && echo "${THOR_SHA256}  b.zip" | sha256sum -c - \
 && unzip -q b.zip -d ~/.ai2thor/releases/${THOR_BUILD} && rm b.zip \
 && chmod 755 ~/.ai2thor/releases/${THOR_BUILD}/${THOR_BUILD} \
 && chmod a+rwx ~ ~/.ai2thor ~/.ai2thor/releases ~/.ai2thor/tmp

# ProcTHOR-10k houses (Apache 2.0; ArchitecTHOR scenes are in the simulator), stored where the package "prior" keeps them.
ARG HOUSES=439193522244720b86d8c81cde2e51e3a4d150cf
RUN mkdir -p ~/.prior/datasets/allenai/procthor-10k && cd ~/.prior/datasets/allenai/procthor-10k \
 && git clone -q https://github.com/allenai/procthor-10k.git ${HOUSES} \
 && git -C ${HOUSES} checkout -q ${HOUSES} && git -C ${HOUSES} lfs pull \
 && echo "{\"main\": \"${HOUSES}\"}" > cache && chmod -R a+rwX ~/.prior

COPY --chown=thor . /opt/selros
CMD ["python", "docker/map_demo.py"]


FROM base AS demo

COPY --chown=thor . /opt/selros
USER thor
CMD ["python", "docker/table_demo.py"]
