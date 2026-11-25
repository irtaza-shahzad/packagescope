FROM node:22-bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends strace \
 && rm -rf /var/lib/apt/lists/*

RUN groupadd --gid 1001 sandbox \
 && useradd --uid 1001 --gid 1001 --create-home --shell /bin/sh sandbox \
 && mkdir -p /sandbox/project \
 && chown -R sandbox:sandbox /sandbox \
 && echo "packagescope sandbox - disposable analysis container" > /etc/packagescope-sandbox

COPY harness.sh collector.js /opt/packagescope/
RUN sed -i 's/\r$//' /opt/packagescope/harness.sh /opt/packagescope/collector.js \
 && chmod 0755 /opt/packagescope/harness.sh

ENV NPM_CONFIG_UPDATE_NOTIFIER=false \
    NPM_CONFIG_FUND=false \
    NPM_CONFIG_AUDIT=false \
    NPM_CONFIG_OFFLINE=true \
    NPM_CONFIG_LOGLEVEL=warn \
    PACKAGESCOPE_SANDBOX=1

USER sandbox
WORKDIR /sandbox/project
ENTRYPOINT ["/opt/packagescope/harness.sh"]
