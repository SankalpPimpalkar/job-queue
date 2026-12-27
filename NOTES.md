# Notes

## Approach
I designed the flow of request/response lifecycle (I attached the design in Readme.md). Later I came up with a final Job Schema. I keep it minimal where it stores client_id, payload, attempts, next_run_at, status amd timestamps followed by id as pk. 

Then I initialized file strucutre using uv and I am using FastAPI for this project. I confugred db and routes and then I wrote services for every functionality like creating a job, getting job by id, get all client jobs, claim next job which uses get next job that simply filters out those clients with 2 jobs running already.

I used the same services for testing. 

## Decisions
I initally thought if using a redis queue and use http headers for managing request rate but just to keep it simple I am using sqlitedb as my queue. I also kept only one worker running to avoid race conditions on claiming same jobs by two or more workers. I skipped the atomic transactions that makes it possible to run a job twice if server crashes. I am not using any authentication layer to keep it simple and user can give any client_ids but it must be a string.  

## Known limitations
1. SQLite is not built for this many writes. Another db like postgres is more suitable for this case
2. Jobs that have executed successfully remains in db. 

## With another day
1. I could add a webhook layer instead of fake job to make it a kind of webhook as a service
2. For webhook functionality instead of clearing completed jobs i could retain it for next run with configurations like schedule run, add logs for each job.
3. With another day I could use postgres with alembic migrations for versioning schema changes. 
3. I could use authentication layer to prevent fake client_ids