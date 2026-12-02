CREATE TABLE post_topic (
	post_id INTEGER NOT NULL, 
	topic_id INTEGER NOT NULL, 
	PRIMARY KEY (post_id, topic_id)
)