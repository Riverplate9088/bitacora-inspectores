FROM alpine:3.19

WORKDIR /data

RUN apk add --no-cache sqlite

COPY db/init.sh /usr/local/bin/init-db.sh
RUN chmod +x /usr/local/bin/init-db.sh

VOLUME ["/data"]

CMD ["sh", "/usr/local/bin/init-db.sh"]
