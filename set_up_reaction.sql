CREATE TABLE reaction (
  post_id    INTEGER NOT NULL REFERENCES post(id) ON DELETE CASCADE,
  author_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  reaction_value      TEXT NOT NULL
  CHECK (LOWER(reaction_value) IN ('like','dislike')),
  PRIMARY KEY (post_id, author_id)          -- one reaction per user per post
);
