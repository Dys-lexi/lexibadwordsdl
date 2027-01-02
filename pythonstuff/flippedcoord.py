import json
import requests
import threading
import time
import traceback
import random
import functools
from rich.console import Console
from psycopg2.extras import Json
import itertools
from initsql import *
# print("meow")
from richlexi import callback, on
# print("mew")
from flask_cors import CORS
from flask import Flask, jsonify, request, send_from_directory, send_file, Response
from waitress import serve
from concurrent.futures import ThreadPoolExecutor, as_completed,wait, FIRST_COMPLETED
print("started weee")
error_console = Console(stderr=True,force_terminal=True)
with open("tokens.txt","r") as f:
    tokens = list(filter(bool,map(str.strip,f)))
with querywrapper() as query:
    query.execute("SELECT table_name,column_name FROM information_schema.columns")
    rows = functools.reduce(lambda a,b: {**a,b[0]:[*a.get(b[0],[]),b[1]]}, query.fetchall(),{})
# a is the accumulater b is the iterable


# try:
#     d = d / 0
# except:
#     error_console.print_exception(show_locals=True)

        
def getbrokengames(donotuse = []):
    time.sleep(1)
    try:
        with querywrapper() as query:
            print("pulling broken rows")
            query.execute("SELECT match_id FROM match WHERE parsedcorrectly=false AND (unix IS NULL OR unix < %s) AND (retrycount < 5 OR retrycount IS NULL) AND match_id <> ALL(%s)",(int(time.time())-3600*6,donotuse))
            print("pulled broken rows")
            return list(map(lambda x: x[0],query.fetchall()))
    except:
        error_console.print_exception(show_locals=True)
        return []

def getrealybrokengames(donotuse = []):
    time.sleep(1)
    try:
        with querywrapper() as query:
            print("pulling realy broken rows")
            query.execute("SELECT match_id FROM match WHERE parsedcorrectly=true AND (unix IS NULL OR unix < %s) AND duration_s IS NULL AND (retrycount < 5 OR retrycount IS NULL) AND match_id <> ALL(%s) ORDER BY retrycount  ASC NULLS FIRST, unix NULLS FIRST, match_id LIMIT 10000",(int(time.time())-3600*6,donotuse))
            print("pulled realy broken rows")
            return list(map(lambda x: x[0],query.fetchall()))
    except:
        error_console.print_exception(show_locals=True)
        return []

def getmissingmatchids(donotuse=()):
    time.sleep(1)
    try:
        print("pulling missing match_ids")
        cutoff = int(time.time()) - 2 * 24 * 3600
        with querywrapper() as query:
            # Estimate age by ID. Rows without a duration can store a retry time in unix.
            query.execute("""
                SELECT match_id, next_id
                FROM (
                    SELECT match_id, lead(match_id) OVER (ORDER BY match_id) AS next_id
                    FROM match
                    WHERE match_id <= (
                        SELECT max(match_id) FROM match
                        WHERE duration_s IS NOT NULL AND unix < %s
                    )
                ) AS neighbors
                WHERE next_id > match_id + 1 LIMIT 10000
            """, (cutoff,))
            gaps = query.fetchall()
        excluded = set(donotuse)
        print("pulled missing matches")
        return [
            missing_id
            for match_id, next_id in gaps
            for missing_id in range(match_id + 1, next_id)
            if missing_id not in excluded
        ]
    except:
        error_console.print_exception(show_locals=True)
        return []

def wrapper(func,*stuff):
    return func, func(*stuff)

def padoutthegames():
    funcs = (getbrokengames,getrealybrokengames,getmissingmatchids)
    with ThreadPoolExecutor(max_workers=100) as executor:
        brokengetter = set(map(lambda x: executor.submit(wrapper,x),funcs))
        yield
        while True:
            done, brokengetter = wait(brokengetter, timeout=0, return_when=FIRST_COMPLETED) 
            if done:
                for thing in map(lambda x: x.result(),done):
                    brokengetter.add(executor.submit(wrapper,thing[0]))
                    yield from thing[1]
            else:
                yield
        



def getnewgames():
    print("here")
    # brokengetter = ThreadPoolExecutor(max_workers=1)
    # future = brokengetter.submit(random.choice((getrealybrokengames,)))
    paddingfuncs = padoutthegames()
    next(paddingfuncs)
    response = None
    print("Here2")
    while True:
        # if nothing finished in brokengetter, do nothing
        # elsewise, get the returnvalue, and submit another getbrokengames()
        now = time.time()
        callback("loadinggames")
        if response != None and len(response) < 500:
            time.sleep(10)
        print("doing new matches")
        with querywrapper() as query:
            # query.execute("SELECT match_id FROM match WHERE parsedcorrectly = false AND (unix IS NULL OR unix < %s) ORDER BY match_id LIMIT 1",(int(time.time())-3600*6,))
            # mostrecentmatchid = query.fetchone() #assume broken matchids are rouuughly next to teach other
            # mostrecentmatchid = mostrecentmatchid and mostrecentmatchid[0]
            if True or not mostrecentmatchid:
            
                query.execute("SELECT match_id FROM match ORDER BY match_id DESC LIMIT 1")
                output = query.fetchone()
                mostrecentmatchid = output and output[0]+1 or 138067450 or 138067446
                # print(output)
                # print(mostrecentmatchid,"mostrecent")
    
        
        r = requests.get( 'https://api.deadlock-api.com/v1/matches/metadata',params={"include_info":"true","limit":10000,"format":"json","order_direction":"asc","min_match_id":mostrecentmatchid,"max_unix_timestamp":int(time.time()-3600*24)})
        if "application/json" not in r.headers.get("Content-Type", "") or not r.ok:
            print(r.text)
            print("failed to parse match metadata")
            time.sleep(60)
            continue
        response = list(set(map(lambda x: x["match_id"],r.json())))
        # print("meow")
        # with querywrapper() as query:
        #     query.execute("SELECT match_id FROM match WHERE parsedcorrectly = true AND match_id = ANY(%s)",(list(response),))
        #     dontneedtoretry = list(map(lambda x: x[0],query.fetchall()))
        # print("getting rid of",len(dontneedtoretry),"duped matches",dontneedtoretry[:10])
        # response = list(filter(lambda x: x not in dontneedtoretry, response))
        # else:
        #     print("redoing broken matches")
        #     # r = requests.get( 'https://api.deadlock-api.com/v1/matches/metadata',params={"include_info":"true","limit":1000,"format":"json","order_direction":"asc","match_ids":",".join(list(map(lambda x: (x[0]),unfinisheddownloads)))})
        #     response =list(map(lambda x: x[0],unfinisheddownloads))
        # print("pulled matches")

#        yield list(map(lambda x: x["match_id"],r.json()))
        padding = len(response)
        response = [*response,*list(filter(lambda x: x,itertools.islice(paddingfuncs,10000-len(response))))]
        # response = [*(random.choice((getrealybrokengames,getbrokengames))()),*response]
        demos =  iwanttoparsealotofmatchids(response)
        response = list(map(lambda x: x in demos and (x,demos[x]) or x , response))
        # random.shuffle(response) # kind of a bad idea, but it'll make parsing faster, as there will no longer be 10k broken in a row
        print("got matches in",f"{time.time() - now:.3f}, doing {padding} new matches")
        callback("loadinggamesdone",len(response),True)
        with ThreadPoolExecutor(max_workers=100) as executor:
            games = (executor.submit(makegamebetterwrapper, game) for game in response)
            completed = 0
            pending = set(itertools.islice(games,50))
            while pending:       
                done, pending = wait(pending, return_when=FIRST_COMPLETED)
                for game in(map(lambda x: x.result() ,done)):
                    completed += 1
                    pending.update(itertools.islice(games, 1))
                    callback("gamerequested",completed,game)
                    if not game:
                        continue
                    
                    yield game

                    
            

        # yield from map(lambda x: functools.partial(makegamebetter,x),response)

def iwanttoparsealotofmatchids(matchids):
    output = {}
    while len(matchids):
        try:
            r = requests.post("https://api.deadlock-api.com/v1/graphql",json={"query":f"{{ match_salts(where: {{ match_id: {{ in: {str(matchids[:1000])} }} }}, limit: 1000) {{ match_id demo_url }} }}"})
            matchids = matchids[1000:]
        # print(json.dumps(r.json(),indent=4))
            if r.ok:
                output = {**output, **dict(map(lambda x: (x["match_id"],x["demo_url"]) ,r.json()["data"]["match_salts"]))}
            else:
                print(r.status_code)
                print(r.text)
        except:
            error_console.print_exception(show_locals=True)
    return output

# print("yipee")
# print(iwanttoparsealotofmatchids([159412141]))
# # print(type(5) == int)

# time.sleep(100)

def makegamebetterwrapper(matchid):
    if type(matchid) == int:
        output = makegamebetter(matchid)
        callback("salted",output and True)
        return output

    with querywrapper() as query:
        query.execute("SELECT parsedcorrectly,unix,duration_s FROM match WHERE match_id = %s LIMIT 1",(matchid[0],))
        output = query.fetchone()
        if output and output[0] and output[2] or output and  output[1] and output[1] > int(time.time())-3600*6: 
            # already parsed
            print("tried to double parse a match",matchid,output, output[1] > int(time.time())-3600*6)
            callback("salted",None)
            return
        # if not output or not output[0]:
            # query.execute("DELETE FROM match WHERE match_id = %s",(matchid,))
        query.execute("INSERT INTO match (match_id,parsedcorrectly,unix,retrycount) VALUES (%s,%s,%s,0) ON CONFLICT (match_id) DO UPDATE SET unix = EXCLUDED.unix, parsedcorrectly = EXCLUDED.parsedcorrectly,  retrycount = match.retrycount + 1",(matchid[0],not bool(matchid[1]),int(time.time())))
        query.commit()   
    # print("yipee",matchid)
    callback("salted",matchid[1] and True or False)
    return matchid[1] or None

def makegamebetter(matchid):
    try:
        now = time.time()
        with querywrapper() as query:
            query.execute("SELECT parsedcorrectly,unix,duration_s FROM match WHERE match_id = %s LIMIT 1",(matchid,))
            output = query.fetchone()
            if output and output[0] and output[2] or output and  output[1] and output[1] > int(time.time())-3600*6: 
                # already parsed
                print("tried to double parse a match")
                return
            # if not output or not output[0]:
                # query.execute("DELETE FROM match WHERE match_id = %s",(matchid,))
            query.execute("INSERT INTO match (match_id,parsedcorrectly,unix,retrycount) VALUES (%s,%s,%s,0) ON CONFLICT (match_id) DO UPDATE SET unix = EXCLUDED.unix, parsedcorrectly = EXCLUDED.parsedcorrectly,  retrycount = match.retrycount + 1",(matchid,False,int(time.time())))
            query.commit()

        r = requests.get(f"https://api.deadlock-api.com/v1/matches/{matchid}/salts",params={"disable_steam":"true"})
        if r.status_code == 429 or r.status_code == 500 or r.status_code == 404 or not r.ok:
            print("429 or 500 status code for",matchid)
            return
        if "application/json" not in r.headers.get("Content-Type", ""):
            print(r.text)
            print("salt failed for",matchid)
            return 
        # print("got salt",matchid)

        if "demo_url" in r.json() and not r.json()["demo_url"]:
            # print("failed here2",r.text)
            with querywrapper() as query:
                # print(matchid)
                query.execute("INSERT INTO match (match_id,parsedcorrectly,unix) VALUES (%s,%s,%s) ON CONFLICT (match_id) DO UPDATE SET parsedcorrectly = %s",(matchid,True,int(time.time()),True))
                query.commit()
            return False
        elif "demo_url" not in r.json():
            print("bad json for",matchid)
            return 
        if (time.time() - now > 5):
            print("took a realy long time doing matchid",matchid)
        return r.json()["demo_url"]
    except Exception as e:
        error_console.print_exception(show_locals=True)


# def matchrepairer():
#     print("fixing matches")
#     with querywrapper() as query:
#         query.execute("""
#             INSERT INTO playermatches (account_id, match_id)
#             SELECT players.account_id, matches.match_id
#             FROM players
#             CROSS JOIN LATERAL unnest(players.match_ids) AS matches(match_id)
#             WHERE matches.match_id IS NOT NULL
#             ON CONFLICT (account_id, match_id) DO NOTHING
#         """)
#         query.commit()
#     print("done")





def parsegame(game,whoparsed):
    try:
    # print(type(game))
        if "broken_reason" in game:
            print("GAME BROKEY",game)
            with querywrapper() as query:
                query.execute("UPDATE match SET retrycount = 10, parsedcorrectly = TRUE  WHERE match_id = %s",(game["match_id"],))
                query.commit()
            callback("broken")
            return
        # now = time.time()
        game = game["results"]["deadlock-chat-messages"]
        # print("saving game",game["match"]["match_id"])

        with querywrapper() as query:
            with lock2:
                query.execute("SELECT game_mode FROM match WHERE match_id = %s",(game["match"]["match_id"],))
                hasalreadybeendone = query.fetchone()
                if hasalreadybeendone and hasalreadybeendone[0]:
                    query.execute("INSERT INTO match (match_id,parsedcorrectly) VALUES (%s,%s) ON CONFLICT (match_id) DO UPDATE SET parsedcorrectly = %s",(game["match"]["match_id"],True,True))
                    query.commit()
                    print("big panic! tried to overwrite a saved row",game["match"]["match_id"])
                    return
            query.execute("DELETE FROM match WHERE match_id = %s",(game["match"]["match_id"],))
            query.execute("INSERT INTO match (match_id,parsedcorrectly,unix) VALUES (%s,%s,%s)",(game["match"]["match_id"],False,int(time.time())))
            # query.commit()
            # print(f"init {time.time()-now:.3f}")
            # now=time.time()
            # print(f"UPDATE match SET {",".join(list(map(lambda x: f"{x} = %s" ,list(filter(lambda x: x in rows["match"],game["match"])))))} WHERE match_id = %s")
            # print((*list(map(lambda x: x[1],filter(lambda x: x[0] in rows["match"],game["match"].items()))),game["match"]["match_id"]))
            game["match"] = {**game["match"],"parsedcorrectly":True,"account_ids": list(map(lambda x: x["account_id"],game["match"]["players"]))}
            # print(f"UPDATE match SET {",".join(list(map(lambda x: f"{x} = %s" ,list(filter(lambda x: x in rows["match"],game["match"])))))} WHERE match_id = %s")
            query.execute(f"UPDATE match SET {",".join(list(map(lambda x: f"{x} = %s" ,list(filter(lambda x: x in rows["match"],game["match"])))))} WHERE match_id = %s",(*list(map(lambda x: type(x[1]) == list and x[0] != "account_ids" and Json(x[1]) or x[1],filter(lambda x: x[0] in rows["match"],game["match"].items()))),game["match"]["match_id"]))
            # query.execute("SELECT COUNT(*) FROM chat WHERE match_id = %s",(game["match"]["match_id"],))
            # output = query.fetchone()
            # if not output or output[0] != len(game["chat"]):
            # for chat_number, data in enumerate(game["chat"]):
            # print(f"update match {time.time()-now:.3f}")
            # now=time.time()
            if game["chat"]:
                # data = {**game["match"],**data,"chat_number":chat_number}
                data = list(map(lambda x: dict(sorted({**game["match"],**x[1],"chat_number":x[0]}.items(),key = lambda x: x[0])),enumerate(game["chat"])))
                # print(data)
                # print(rows[table])
                # print(list(filter(lambda x: x in rows[table],data)))
                # print(f"INSERT INTO {table} ({",".join(list(filter(lambda x: x in rows[table],data)))}) VALUES ({",".join(["%s"]*len(list(filter(lambda x: x in rows[table],data))))})")
                # print(list(map(lambda x: x[1],filter(lambda x: x[0] in rows[table],data.items()))))
                # columns = list(filter(lambda x: x in rows["chat"],data[0]))
                query.execute_values(f"INSERT INTO {"chat"} ({",".join(rows["chat"])}) VALUES %s ON CONFLICT DO NOTHING",  list(map(lambda x: list(map(lambda y: x.get(y) ,rows["chat"])),data)))
            # query.execute("SELECT COUNT(*) FROM items WHERE match_id = %s",(game["match"]["match_id"],))
            # output = query.fetchone()
            # if not output or output[0] != len(game.get("items",[])):
            # print(f"chat {time.time()-now:.3f}")
            # now=time.time()
            if game["items"]:
            # for item_number, data in enumerate(game["items"]):
            #     data = {**game["match"],**data,"item_number":item_number}#,"imbuedability":Json(data["imbuedability"])}
                data = list(map(lambda x: dict(sorted({**game["match"],**x[1],"item_number":x[0]}.items(),key = lambda x: x[0])),enumerate(game["items"])))
                # columns = list(filter(lambda x: x in rows["items"],data[0]))
                query.execute_values(f"INSERT INTO {"items"} ({",".join(rows["items"])}) VALUES %s ON CONFLICT DO NOTHING",  list(map(lambda x: list(map(lambda y: x.get(y) ,rows["items"])),data)))
            # query.execute("SELECT COUNT(*) FROM events WHERE match_id = %s",(game["match"]["match_id"],))
            # output = query.fetchone()
            # if not output or output[0] != len(game["events"]):
            # print(f"items {time.time()-now:.3f}")
            # now=time.time()
            for event_number,data in enumerate(game["events"]):
                
                # print(list(map(lambda x: x.removeprefix("attacker_") ,rows["events"])),"wqdwqdwq")
                # print("eee",data["assists"])
                for i,thing in enumerate(data["assists"] or []) :
                    data["assists"][i] = dict(filter(lambda x: x[0] in list(map(lambda x: x.removeprefix("killer_") ,rows["events"])),thing.items()))
                data = {**game["match"],**data,"event_number":event_number,"assists":Json(data["assists"])}
            if game["events"]:
                data = list(map(lambda x: dict(sorted({**game["match"],**x[1],"event_number":x[0],"assists":Json(list(map(lambda y: dict(filter(lambda x: x[0] in list(map(lambda z: z.removeprefix("killer_") ,rows["events"])),y.items())) , x[1].get("assists") or [])) or None)}.items(),key = lambda x: x[0])),enumerate(game["events"])))
                # print(json.dumps(data,indent=4))
                # break
                # print(f"INSERT INTO {"events"} ({",".join(list(filter(lambda x: x in rows["events"],data)))}) VALUES ({",".join(["%s"]*len(list(filter(lambda x: x in rows["events"],data))))})")
                # print(list(map(lambda x: x[1],filter(lambda x: x[0] in rows["events"],data.items()))))
                # columns = list(filter(lambda x: x in rows["events"],{*data[0],"first_blood"}))
                query.execute_values(f"INSERT INTO {"events"} ({",".join(rows["events"])}) VALUES %s ON CONFLICT DO NOTHING", list(map(lambda x: list(map(lambda y: x.get(y) ,rows["events"])),data)))
                # query.execute(f"INSERT INTO {"events"} ({",".join(list(filter(lambda x: x in rows["events"],data)))}) VALUES ({",".join(["%s"]*len(list(filter(lambda x: x in rows["events"],data))))}) ON CONFLICT DO NOTHING",list(map(lambda x: x[1],filter(lambda x: x[0] in rows["events"],data.items()))))
            # print(f"events {time.time()-now:.3f}")
            # now=time.time()
            if game["match"]["players"]:
                # print(f"INSERT INTO {"players"} ({",".join(list(filter(lambda x: x in rows["players"],data)))}) VALUES ({",".join(["%s"]*len(list(filter(lambda x: x in rows["players"],data))))}) ON CONFLICT (account_id) DO UPDATE SET {",".join(list(map(lambda x: f"{x} = %s" ,list(filter(lambda x: x in rows["players"],data)))))}")
                # print(f"INSERT INTO {"players"} ({",".join(list(filter(lambda x: x in rows["players"],{**data,"match_ids":[game["match"]["match_id"]]})))}) VALUES ({",".join(["%s"]*len(list(filter(lambda x: x in rows["players"],data))))}) ON CONFLICT (account_id) DO UPDATE SET {",".join(list(map(lambda x: f"{x} = %s",list(filter(lambda x: x in rows["players"],data)))))}, match_ids = players.match_ids || %s")
                # print((*list(map(lambda x: x[1],filter(lambda x: x[0] in rows["players"],{**data,"match_ids":[game["match"]["match_id"]]}.items()))),*list(map(lambda x: x[1],filter(lambda x: x[0] in rows["players"],{**data,"match_ids":[game["match"]["match_id"]]}.items())))))
                # print(list(map(lambda x: x[1],filter(lambda x: x[0] in rows["players"],data.items()))))
                data = game["match"]["players"]
                data = list(map(lambda x: {**x,"personaname":x["personaname"] or ""}, data))
                # columns = list(filter(lambda x: x in rows["players"],data[0]))
                query.execute_values(
                    f"""INSERT INTO players ({", ".join(rows["players"])}) VALUES %s
                        ON CONFLICT (account_id) DO UPDATE
                        SET personaname = EXCLUDED.personaname
                        WHERE players.personaname IS DISTINCT FROM EXCLUDED.personaname""",
                    [[player.get(column) for column in rows["players"]] for player in data],
                )
                # query.execute(f"INSERT INTO {"players"} ({",".join(list(filter(lambda x: x in rows["players"],data)))}) VALUES ({",".join(["%s"]*len(list(filter(lambda x: x in rows["players"],data))))}) ON CONFLICT (account_id) DO UPDATE SET {",".join(list(map(lambda x: f"{x} = %s",list(filter(lambda x: x in rows["players"],data)))))}",(*list(map(lambda x: x[1],filter(lambda x: x[0] in rows["players"],data.items()))),*list(map(lambda x: x[1],filter(lambda x: x[0] in rows["players"],data.items())))))
                # print(f"INSERT INTO playermatches ({",".join(list(filter(lambda x: x in rows["playermatches"],{**{**data,"match_id":game["match"]["match_id"]},"match_id":game["match"]["match_id"]})))}) VALUES ({",".join(["%s"]*len(list(filter(lambda x: x in rows["playermatches"],{**data,"match_id":game["match"]["match_id"]}))))}) ON CONFLICT DO NOTHING")
                data = list(map(lambda x: {**game["match"],**x},game["match"]["players"]))
                # columns = list(filter(lambda x: x in rows["playermatches"],data[0]))
                query.execute_values(f"INSERT INTO {"playermatches"} ({",".join(rows["playermatches"])}) VALUES %s  ON CONFLICT DO NOTHING",list(map(lambda x: list(map(lambda y: x.get(y) ,rows["playermatches"])),data)))
                # query.execute(f"INSERT INTO playermatches ({",".join(list(filter(lambda x: x in rows["playermatches"],{**data,"match_id":game["match"]["match_id"]})))}) VALUES ({",".join(["%s"]*len(list(filter(lambda x: x in rows["playermatches"],{**data,"match_id":game["match"]["match_id"]}))))}) ON CONFLICT DO NOTHING",list(map(lambda x: x[1],filter(lambda x: x[0] in rows["playermatches"],{**data,"match_id":game["match"]["match_id"]}.items()))))
                # query.execute("INSERT INTO aliases (account_id, personaname, first_match_id, last_match_id) VALUES (%s, %s, %s, %s) ON CONFLICT (account_id, personaname) DO UPDATE SET first_match_id = LEAST(aliases.first_match_id, EXCLUDED.first_match_id), last_match_id = GREATEST(aliases.last_match_id, EXCLUDED.last_match_id)", (data["account_id"], data["personaname"], game["match"]["match_id"], game["match"]["match_id"]))
                data = list(map(lambda x: {"account_id": x["account_id"], "personaname": x["personaname"] or "", "first_match_id": game["match"]["match_id"], "last_match_id": game["match"]["match_id"]}, game["match"]["players"]))
                # columns = list(filter(lambda x: x in rows["aliases"], data[0]))
                query.execute_values(
                    f"""INSERT INTO aliases ({", ".join(rows["aliases"])}) VALUES %s
                        ON CONFLICT (account_id, personaname) DO UPDATE
                        SET first_match_id = LEAST(aliases.first_match_id, EXCLUDED.first_match_id),
                            last_match_id = GREATEST(aliases.last_match_id, EXCLUDED.last_match_id)
                        WHERE aliases.first_match_id IS DISTINCT FROM LEAST(aliases.first_match_id, EXCLUDED.first_match_id)
                           OR aliases.last_match_id IS DISTINCT FROM GREATEST(aliases.last_match_id, EXCLUDED.last_match_id)""",
                    [[alias.get(column) for column in rows["aliases"]] for alias in data],
                )
            # print(f"players {time.time()-now:.3f}")
            # now=time.time()
            query.execute("INSERT INTO whoparsed (parser,match_id) VALUES (%s,%s) ON CONFLICT (match_id) DO UPDATE SET parser = %s",(whoparsed,game["match"]["match_id"],whoparsed))
            query.commit()
            # print(f"commit {time.time()-now:.3f}")
            # now=time.time()
        # print("saved game",game["match"]["match_id"],(int(time.time()-game["match"]["unix"])//3600),"h", int(((time.time()-game["match"]["unix"]) % 3600) // 60),"m", int((time.time()-game["match"]["unix"]) % 60),"s behind",f"Pending save tasks: {parser._work_queue.qsize()}")
        callback("savedgame",game["match"]["match_id"],int(time.time()-game["match"]["unix"]),parser._work_queue.qsize(),whoparsed)
    except:
        try:
            print("broken game:", game["match"]["match_id"])
        except:pass
        error_console.print_exception(show_locals=True)

# @on("savedgame")
# def savedgame(match_id,timetosave,savequeue,whoparsed):
#     with querywrapper() as query:
#         query.execute("INSERT INTO whoparsed (parser,match_id) VALUES (%s,%s) ON CONFLICT (match_id) DO UPDATE SET parser = %s",(whoparsed,match_id,whoparsed))
#         query.commit() 
    
def main():
    # threading.Thread(target=parseplayers,daemon=True).start()
    # threading.Thread(target=matchrepairer,daemon=True).start()
    with querywrapper() as query:
        # now = time.time()
        query.execute("SELECT parser,COUNT(*) FROM whoparsed GROUP BY parser")
        callback("whoparsed",dict(query.fetchall()))
        
        # print("YIPEEE",time.time()-now,output)
    CORS(app, resources={r"/*": {"origins": ["*.lexi.tf","lexi.tf","*"] or "*"}})
    serve(app, host="0.0.0.0", port=3441, threads=20, connection_limit=200) 
lock = threading.Lock()
lock2 = threading.Lock()
app = Flask(__name__)
games = getnewgames()
parser = ThreadPoolExecutor(max_workers=10)

@app.before_request
def before_request():
    # print("woag")
    
    if request.method == "OPTIONS":
        return
    
    if request.headers.get("token") not in tokens and "token" in request.headers:
        with lock:
            tokens.append(request.headers.get("token"))
        with open("tokens.txt","a") as f:
            f.write("\n"+request.headers.get("token"))
        print("invalid header",request.headers.get("token"))
    elif "token" not in  request.headers:
        return "pants"
        # return {"error": "pants"}, 401
    callback("heardfrom", request.headers["token"])

@app.route("/submitdemo",methods=["POST"])
def submitdemo():
    # print("parsed",len(request.get_json()),"games with",request.headers["token"])
    # return {"pants":"what"}
    if len(request.get_json()) > 100:
        return {"oh god pls no","pants"}
    for game in request.get_json():
        # print("parsed game",game["results"]["deadlock-chat-messages"]["match"]["match_id"],"with",request.headers["token"])
        parser.submit(parsegame, game,request.headers["token"]),
    callback("submitdemo", request.headers["token"],len(list(filter(lambda x: "broken_reason" not in x,request.get_json()))),parser._work_queue.qsize())
    return {"great":"good"}

@app.route("/geturls",methods=["POST"])
def geturls():
    payload = request.get_json()
    requested = payload["count"]
    now = time.time()
    callback("geturl", request.headers["token"],requested)
    if requested > 1000:
        print("got a request for", requested, "demos from", request.headers["token"],
            "finished demos:", payload.get("finished_count", "unknown"))


    if lock.acquire(timeout=30):
        try:
            demos = list(itertools.islice(games,min(requested,50)))
        except:
            error_console.print_exception(show_locals=True)
        finally:
            lock.release()
    else:
        return []
    # print(toparse)
    # print("sent",len(demos),"demos to",request.headers["token"],"in",f"{time.time()-now:.3f} seconds")
    return demos


if __name__ == "__main__":
    main()



# match_id = game["match"]["match_id"]
# item_rows = [
#     (
#         match_id,
#         item_number,
#         item.get("game_time"),
#         item.get("tick"),
#         item.get("account_id"),
#         item.get("item"),
#         item.get("bought"),
#         item.get("imbuedability"),
#         item.get("kills"),
#         item.get("deaths"),
#         item.get("assists"),
#         item.get("souls"),
#     )
#     for item_number, item in enumerate(game.get("items", []))
# ]

# if item_rows:
#     execute_values(
#         query.c,
#         """
#         INSERT INTO items (
#             match_id, item_number, game_time, tick, account_id, item,
#             bought, imbuedability, kills, deaths, assists, souls
#         ) VALUES %s
#         """,
#         item_rows,
#         page_size=500,
#     )
# cargo build --locked --release --bin haste-client
