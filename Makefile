run:
	docker compose up --build 


run-bg:
	docker compose up --build -d


test:
	docker compose -f docker-compose-test.yaml up --build