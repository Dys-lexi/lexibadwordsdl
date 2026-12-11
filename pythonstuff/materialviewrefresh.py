from initsql import *
import threading
import time

def refreshmaterials():
    time.sleep(3600)
    while True:
        print("refreshing view")
        with querywrapper() as query:
            query.execute("SELECT matviewname FROM pg_matviews")
            for table in map(lambda x: x[0],query.fetchall()):
                print("doing",table)
                query.execute(f"REFRESH MATERIALIZED VIEW CONCURRENTLY {table}")
            query.commit()
        print("DONE :D")
        time.sleep(3600*12)

threading.Thread(target=refreshmaterials).start()