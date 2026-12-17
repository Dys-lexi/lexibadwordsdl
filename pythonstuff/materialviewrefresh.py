from initsql import *
import threading
import time
import requests
import traceback
print("yippee")
def refreshmaterials():
    time.sleep(3600)
    while True:
        print("refreshing view")
        with querywrapper() as query:
            query.execute("SELECT matviewname FROM pg_matviews")
            for table in map(lambda x: x[0],query.fetchall()):
                print("doing",table)
                now = time.time()
                query.execute(f"REFRESH MATERIALIZED VIEW CONCURRENTLY {table}")
                print("did",table,"in",f"{time.time()-now:.3f}s")
            query.commit()
        print("DONE :D")
        time.sleep(3600*2)

def parseplayers():
    while True:
        sleeptime = 30
        with querywrapper() as query:
            query.execute("SELECT account_id FROM players WHERE last_updated IS NULL or last_updated < %s LIMIT 1000",(int(time.time())-86400*60,))
            output = query.fetchall()
        if not output: 
            time.sleep(120)
            continue
        if len(output) > 800:
            sleeptime = 2
        # if len(output) < 300:
        #     sleeptime = 120
        try:
            print("requesting steamids")
            response = requests.get("https://api.deadlock-api.com/v1/players/steam",params={"account_ids":",".join(list(map(lambda x: str(x[0]),output)))})
        except requests.ConnectionError as error:
            time.sleep(120)
            continue
        if not response.ok:
            print("steam request broke",response.text)
            time.sleep(120)
            continue
        try:
            now = time.time()
            profiles = response.json()
            print("doing", len(profiles), "steamids")
            updates = {}
            for person in profiles:
                account_id = int(person["account_id"])
                updates[account_id] = (
                    account_id,
                    person["personaname"],
                    person["profileurl"],
                    person["avatar"].rsplit("/", 1)[1].split(".")[0],
                    int(now),
                )
            if updates:
                with querywrapper() as query:
                    query.execute_values(
                        """UPDATE players AS p
                           SET personaname = v.personaname, profileurl = v.profileurl,
                               avatar = v.avatar, last_updated = v.last_updated
                           FROM (VALUES %s) AS v(account_id, personaname, profileurl, avatar, last_updated)
                           WHERE p.account_id = v.account_id""",
                        updates.values(),
                        page_size=len(updates),
                    )
                    query.commit()
            print("did steamids in",f"{time.time()-now:.3f}")
        except:
            print(response.text)
            traceback.print_exc()
        time.sleep(sleeptime)


threading.Thread(target=refreshmaterials).start()
threading.Thread(target=parseplayers).start()
