# Development log

Entries are taken from the Git history of this repository. Dates are Git author timestamps in UTC.

## 2026-11-12 19:12 - Register and login module

- **Milestone:** Milestone 1: Initial setup
- **Commit:** [57c5c29](https://github.com/bshett01/Piazza-application/commit/57c5c29af10274801d157467649fde493ca22d3f)
- **Work completed:** Register and login module
- **Key decision or problem:** Passwords are hashed with Argon2 (pwdlib) and never stored in plain text. Login returns a JWT bearer token that expires after 30 minutes. Email is unique, so a duplicate registration returns 409.


## 2026-11-18 21:07 - Implement basic post creation and topic validation

- **Commit:** [975530c](https://github.com/bshett01/Piazza-application/commit/975530c4fe933a8b4c2afb5a74cc6b16dd4e86d2)
- **Work completed:** Implement basic post creation and topic validation
- **Key decision or problem:** Posts and topics are linked through a post_topic table, and a reaction's key is (post_id, author_id), so the database allows only one reaction per user per post. SQLite returns datetimes without a timezone, so expiry times are converted to UTC before comparing, and status is calculated at request time from expires_at.
has context menu


## 2026-11-28 20:02 - Implemented reaction and added test cases

- **Commit:** [11bbe5a](https://github.com/bshett01/Piazza-application/commit/11bbe5a5c95231fc2d254ea4f71bcf5b190dd3c8)
- **Work completed:** Implemented reaction and added test cases
- **Key decision or problem:**  Added Reaction router or endpoint

## 2026-11-28 20:12 - Set reaction and updated tests

- **Commit:** [68718ca](https://github.com/bshett01/Piazza-application/commit/68718ca6c539e70e63ae280167c66e4e97008aca)
- **Work completed:** Set reaction and updated tests
- **Key decision or problem:** Updated the logic for reaction router

## 2026-12-02 20:59 - Implement post topics, reactions, expiry handling and tests

- **Milestone:** Milestone 2: Application development
- **Commit:** [20a372b](https://github.com/bshett01/Piazza-application/commit/20a372bb99a7bf9d5d6de53a5775cf8d78e61986)
- **Work completed:** Implement post topics, reactions, expiry handling and tests
- **Key decision or problem:** Identified the need to add postopic table and post table was normalized. Added Sleep function to handle expirt posts however later realized it is not best approach and later handled with Patch time.

## 2026-12-09 18:00 - a.Modified implementation of post.py created helper function for ease of code reusability b.Fix topic seeding and database configuration c.added more test cases d.implemented comment functionality and most active end point

- **Commit:** [fec3acc](https://github.com/bshett01/Piazza-application/commit/fec3accc126fe76f6d69c205b6a119948543be88)
- **Work completed:** a.Modified implementation of post.py created helper function for ease of code reusability b.Fix topic seeding and database configuration c.added more test cases d.implemented comment functionality and most active end point

## 2026-12-10 22:47 - a.removed try and exception from  most-active topic b. completed all 20 test cases c. add edge case tests

- **Commit:** [e84a7bd](https://github.com/bshett01/Piazza-application/commit/e84a7bd2878bfe0bc4310338b1f3e103d6503ed4)
- **Work completed:** a.removed try and exception from  most-active topic b. completed all 20 test cases c. add edge case tests


## 2026-12-11 17:34 - Add expiry boundary and persistence tests and endpoint Health

- **Milestone:** Milestone 3: Automated testing
- **Commit:** [cf1c491](https://github.com/bshett01/Piazza-application/commit/cf1c491e8c76bab9ddfaa1e38de652f594a081a7)
- **Work completed:** Add expiry boundary and persistence tests and endpoint Health


## 2026-12-11 19:39 - Piazza application where JWT modfied

- **Commit:** [356f70c](https://github.com/bshett01/Piazza-application/commit/356f70c6374f86fccc55498f2563c25ae891594f)
- **Work completed:** Piazza application where JWT modfied


## 2026-12-11 22:25 - Piazza application changed () to[] in jwt

- **Commit:** [4d53668](https://github.com/bshett01/Piazza-application/commit/4d536681ff1cbef6ab192ce540304e4d3d505924)
- **Work completed:** Piazza application changed () to[] in jwt

## 2026-12-11 22:35 - Add Docker configuration

- **Milestone:** Milestone 4: Containerisation
- **Commit:** [c9783fb](https://github.com/bshett01/Piazza-application/commit/c9783fb153f2a447a2ff19f7e067a59c80640887)
- **Work completed:** Add Docker configuration


## 2026-12-12 00:44 - added K8s file

- **Milestone:** Milestone 5: Kubernetes deployment
- **Commit:** [7daf1ec](https://github.com/bshett01/Piazza-application/commit/7daf1ecf13f179636c29e862cc7d6724a32347ca)
- **Work completed:** added K8s file


## 2026-12-12 03:17 - Update home endpoint for Version 2

- **Commit:** [ac6e638](https://github.com/bshett01/Piazza-application/commit/ac6e6386ad25128d760b1751a2413e7471bcea40)
- **Work completed:** Update home endpoint for Version 2


## 2026-12-13 21:25 - Removed secret file,databasefiles, compiled python files and adding the example configuration with place holders

- **Commit:** [9b98bb3](https://github.com/bshett01/Piazza-application/commit/9b98bb3a7ebd402929f7ad98b12382b510cd2649)
- **Work completed:** Removed secret file,databasefiles, compiled python files and adding the example configuration with place holders


## 2026-12-13 21:29 - commit message     a. In reaction.py Expiry of post is checked before post owner reaction on the post as per API contract (409 before 403) b. posts query paramter had topics now renamed to topic (post.py , get_posts impacted)                                                                                                                                                     c. TC09 matches b. scenario i.e query paramter is moodified accordingly                                                                                                d.TC12 had two comments earlier, now it has 4 comments as per the requirement and result is checked                                                                    e.TC15 now checks the response                                                                                                                                        f. Comment endpoint now matches the contract                                                                                                                           g. Comments now record their creation time

- **Commit:** [b10dbf1](https://github.com/bshett01/Piazza-application/commit/b10dbf116b45bf91771ed356ec99a745071ec1d0)
- **Work completed:** commit message     
a. In reaction.py Expiry of post is checked before post owner reaction on the post as per API contract (409 before 403) 
b. posts query paramter had topics now renamed to topic (post.py , get_posts impact                                                                                                                                  c. TC09 matches b. scenario i.e query paramter is moodified accordingly                                                                                                
d.TC12 had two comments earlier, now it has 4 comments as per the requirement and result is checked                                                                    
e.TC15 now checks the response                                                                                                                                f. Comment endpoint now matches the contract                                                                                                                           g. Comments now record their creation time


## 2026-12-13 21:41 - your sentence: added the test results

- **Commit:** [c961c75](https://github.com/bshett01/Piazza-application/commit/c961c7599b801a702914a3c76339d9bb5f77b1ce)
- **Work completed:** your sentence: added the test results


## 2026-12-13 22:08 - f modified deployment.yaml i.e changed v1 to v3 since already code was deployed to container before b. modified gitignore so unit tests are added

- **Commit:** [6135245](https://github.com/bshett01/Piazza-application/commit/6135245fdf7405a7d4475ec717ffd8be67a351c0)
- **Work completed:** f modified deployment.yaml i.e changed v1 to v3 since already code was deployed to container before b. modified gitignore so unit tests are added


## 2026-12-13 22:34 - modified env config file

- **Commit:** [644ca18](https://github.com/bshett01/Piazza-application/commit/644ca18d444c88d06bb66bcab617b134ccc8b1ec)
- **Work completed:** modified env config file


## 2026-12-13 22:36 - modified username in deployment file

- **Commit:** [dc0a7ff](https://github.com/bshett01/Piazza-application/commit/dc0a7ffef9efae99ac8a23bf4b92848178641da7)
- **Work completed:** modified username in deployment file

## 2026-12-14 01:54 - Fix Docker Hub image reference for Kubernetes

- **Commit:** [a65b6e2](https://github.com/bshett01/Piazza-application/commit/a65b6e274278a67217cca76516de8d40d4d4af29)
- **Work completed:** Fix Docker Hub image reference for Kubernetes

## 2026-12-14 02:02 - Fix Docker Hub image reference for Kubernetes

- **Commit:** [2cd3fb2](https://github.com/bshett01/Piazza-application/commit/2cd3fb2d4a9cd6068f24c6a6c5ee12a94f0086cd)
- **Work completed:** Fix Docker Hub image reference for Kubernetes
