docker exec -it lifely-postgres psql -U postgres -d lifely
docker start lifely-postgres

adb devices
adb reverse tcp:8000 tcp:8000
adb reverse --list