from initsql import *
import threading
import time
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

threading.Thread(target=refreshmaterials).start()