CREATE TABLE topic (
  id   INTEGER PRIMARY KEY,
  topic_name TEXT NOT NULL UNIQUE
       CHECK (LOWER(topic_name) IN ('politics', 'health', 'sport', 'tech'))
);


INSERT INTO topic (id,topic_name)
VALUES (1,'Politics');

INSERT INTO topic (id,topic_name)
VALUES (2,'Health');

INSERT INTO topic (id,topic_name)
VALUES (3,'Sport');

INSERT INTO topic (id,topic_name)
VALUES (4,'Tech');