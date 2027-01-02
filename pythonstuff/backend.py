import json
import requests
import threading
import time
import traceback
import random
import hashlib
from flask_socketio import SocketIO, emit
import functools
from psycopg2 import sql
# from flask_limiter import Limiter
# from flask_limiter.util import get_remote_address
from concurrent.futures import ThreadPoolExecutor, as_completed,wait, FIRST_COMPLETED
from psycopg2.extras import Json
from initsql import *
from concurrent.futures import ThreadPoolExecutor, as_completed,wait, FIRST_COMPLETED
from flask_cors import CORS
from cachetools import cached, LRUCache, TTLCache
from steamid_converter import Converter
from flask import Flask, jsonify, request, send_from_directory, send_file, Response
from waitress import serve
import re
pattern = getbadwords()
print("hello world")
nextlucky = {"running":False,"lucky":[]}
mylovelyratelimitthing = {}
lock = threading.Lock()
lock2 = threading.Lock()
@cached(cache=TTLCache(maxsize=1024, ttl=900))
def toaccountid(steamid):
    try:
        escaped = str(steamid).replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_').replace("https://","").replace("steamcommunity.com/profiles/","").removesuffix("/").strip()
        # print("e",(escaped.endswith("/") and escaped[:-1] or escaped).replace("https://steamcommunity.com/profiles/",""))
        return int(Converter.to_steamID3((escaped.endswith("/") and escaped[:-1] or escaped).replace("https://steamcommunity.com/profiles/","")).rsplit(":",1)[1].removesuffix("]"))
    except: 
        if escaped.isdigit():
            return (toaccountid(76561197960265728+int(escaped)))

def tomatchid(match_id_mabie):
    if not match_id_mabie.isdigit():
        return False
    with querywrapper() as query:
        query.execute("SELECT match_id FROM match WHERE match_id = %s",(match_id_mabie,))
        output = query.fetchone()
        return bool(output and output[0])
# print(Converter.to_steamID3(76561198988695461))
# print(toaccountid(1028429733+76561197960265728 ))
# print(toaccountid(1028429733 ))
@cached(cache=TTLCache(maxsize=1000, ttl=3600))
def mostrecentmatch(account_id):
    with querywrapper() as query:
        query.execute("SELECT p.match_id, m.unix FROM playermatches p INNER JOIN match m ON m.match_id = p.match_id WHERE account_id = %s ORDER BY match_id DESC LIMIT 1", (account_id,))
        row = query.fetchone()
        return {"match_id": row[0], "unix": row[1]} if row else {}
@cached(cache=TTLCache(maxsize=1000, ttl=3600))
def searchforplayer(name,limit=100,offset=0,strict=False):
    now = time.time()
    limit = int(limit)
    offset = int(offset)
    output = None
    with ThreadPoolExecutor() as runner:
        future = runner.submit(tomatchid,name)
        selectstring = "SELECT p.account_id, p.personaname, p.avatar, p.profileurl, m.matches AS matchcount FROM players AS p LEFT JOIN playermatchcount AS m ON m.account_id = p.account_id"  
        if not name and not output:
            with querywrapper() as query:
                query.execute(f"SELECT * FROM noname ORDER BY matchcount DESC LIMIT %s",(limit,))
                output = list(query.fetchall())
        if len(name) <= 2 and not output:
            with querywrapper() as query:
                
                query.execute("SELECT l.account_id, l.personaname, p.avatar, p.profileurl, l.matches AS matchcount FROM shortnames AS l   LEFT JOIN players AS p ON l.account_id = p.account_id WHERE l.personaname ILIKE %s  ORDER BY l.personaname ILIKE %s DESC, l.matches DESC LIMIT %s",(f"{name}%",name,limit) )
                output = list(query.fetchall())
            # print(f"{name} {time.time() - now:.3f}")
            # return list(map(lambda x: ({"account_id":x[0],"personaname":x[1],"avatar":x[2],"profileurl":x[3],"match_count":x[4]}),output))
            # return []

        if not (accountid := toaccountid(name)) and len(name.rsplit("id/")) == 2 and not strict and not output:
            with querywrapper() as query:
                print(f"{name.rsplit("id/",1)[1].replace("/","")}")
                query.execute(f"{selectstring} WHERE p.profileurl LIKE %s",(f"https://steamcommunity.com/id/{name.rsplit("id/",1)[1].replace("/","")}/",))
                output = query.fetchone()
                # print("here1",output)
        elif accountid or strict and not output:
            with querywrapper() as query: 
                query.execute(f"{selectstring} WHERE p.account_id = %s",(accountid,))
                
                output = query.fetchone()   
                # print("HERE")
                # if not output:
                #     output = (0,"Unknown","fef49e7fa7e1997310d705b2a6158ff8dc1cdfeb","https://store.steampowered.com/",[])
        # else: output = None
        if output:
            output = [output] if type(output) != list else output
        else:

            with querywrapper() as query:
                # print("here")
                # query.execute(f"EXPLAIN ANALYZE {selectstring} WHERE p.personaname ILIKE %s ORDER BY m.matches DESC, LENGTH(p.personaname) LIMIT %s OFFSET %s", (f"%{name}%", limit, offset))
                # name = f"{(name).replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')}"
                # print(f"{name!r} before SELECT: {time.time() - now:.3f}s")
                # query.execute(f"SET track_io_timing = on; EXPLAIN  (ANALYZE, BUFFERS, SETTINGS) {selectstring} WHERE p.personaname ILIKE %s ORDER BY p.personaname ILIKE %s DESC,  m.matches DESC NULLS LAST, LENGTH(p.personaname) LIMIT %s OFFSET %s", (f"%{name}%", name,limit, offset))

                # print("meow","\n".join(list(map(str,query.fetchall()))))
                query.execute(f"{selectstring} WHERE p.personaname ILIKE %s ORDER BY p.personaname ILIKE %s DESC,  m.matches DESC NULLS LAST, LENGTH(p.personaname) LIMIT %s OFFSET %s", (f"%{name}%", name,limit, offset))
                # print(f"{name!r} after SELECT: {time.time() - now:.3f}s")            
                output = query.fetchall()
                

                # query.execute(f"{selectstring} WHERE p.personaname ILIKE %s LIMIT %s OFFSET %s",(f"%{(name).replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')}%",limit,offset))
                # plan = "\n".join(row[0] for row in query.fetchall())
                # print(plan)
        print(f"{name} {time.time() - now:.3f}")
        if future.result() and not offset:
            output.append((0,"Deadlock Match Found!","","",name))
    return list(map(lambda x: ({"account_id":x[0],"personaname":x[1],"avatar":x[2],"profileurl":x[3],"match_count":x[4]}),output))

# print(searchforplayer("[U:1:1028429733]"))
# print(json.dumps(searchforplayer("soft cl"),indent=4))
@cached(cache=TTLCache(maxsize=1024, ttl=900))
def getmatchids(account_id,limit,offset):
    now = time.time()
    with querywrapper() as query:
        
        # print("hereish",account_id,limit,offset)
        query.execute("SELECT match_id FROM playermatches WHERE account_id = %s ORDER BY match_id DESC LIMIT %s OFFSET %s",(account_id,limit or 9999999,offset or 0))
        # print("eee",time.time() - now,"hereish",account_id,limit,offset)
        return list(map(lambda x: x[0],query.fetchall()))

def getmatchinfo(match_id):
    with querywrapper() as query:
        # now = time.time()
        query.execute("SELECT game_mode, duration_s, match_mode, players, teams, unix, winning_team FROM match WHERE match_id = %s",(match_id,))
        # print(time.time() - now)
        stuff = query.fetchone()
        if not stuff:
            return
        return {"game_mode":stuff[0], "duration_s":stuff[1], "match_mode":stuff[2], "players":dict(map(lambda x: (x["account_id"],x),stuff[3])), "teams":dict(map(lambda x: (x["team"],x),stuff[4])), "unix":stuff[5], "winning_team":stuff[6]}

@cached(cache=TTLCache(maxsize=1024, ttl=900))
def getmatches(account_id,column="account_id"):
    assert column in ["account_id","match_id"]
    if column == "account_id":
        with querywrapper() as query:
            query.execute(f"SELECT match_ids FROM players WHERE {column} = %s",(account_id,))
            output = query.fetchone()
    else:
        output = [[account_id]]
    matches = {}
    for matchid in output[0]:
        matches[matchid] = gething("match",matchid,"match_id")
    return matches

@cached(cache=TTLCache(maxsize=1024, ttl=900))
def gething(table, account_id,column = "account_id"):
    assert column in ["account_id","match_id"]
    with querywrapper() as query:
        query.execute("SELECT table_name,column_name FROM information_schema.columns")
        rows = functools.reduce(lambda a,b: {**a,b[0]:[*a.get(b[0],[]),b[1]]}, query.fetchall(),{})
        query.execute(f"SELECT {",".join(rows[table])} FROM {table} WHERE {column} = %s",(account_id,))
        return functools.reduce(lambda a,b: {**a,b[rows[table].index("match_id")]:[*a.get(b[rows[table].index("match_id")],[]),dict(zip(rows[table],b,strict=True))]} , query.fetchall(),{})
@cached(cache=TTLCache(maxsize=1024, ttl=900))
def getevents(account_id,match_id=False):
    with querywrapper() as query:
        query.execute("SELECT table_name,column_name FROM information_schema.columns")
        rows = functools.reduce(lambda a,b: {**a,b[0]:[*a.get(b[0],[]),b[1]]}, query.fetchall(),{})
        query.execute(f"SELECT {",".join(rows["events"])} FROM events WHERE ({match_id and "match_id" or "killer_account_id"} = %s OR {match_id and "match_id" or "victim_account_id"} = %s)",(account_id,account_id))
        return functools.reduce(lambda a,b: {**a,b[rows["events"].index("match_id")]:[*a.get(b[rows["events"].index("match_id")],[]),dict(zip(rows["events"],b,strict=True))]} , query.fetchall(),{})


def statsc():
    print("here")
    counts = {}
    with querywrapper() as query:
        query.execute("""
            SELECT schemaname, tablename FROM pg_catalog.pg_tables
            WHERE schemaname = current_schema()
        """)
        for schema, table in query.fetchall():
            if table != "match": continue
            
            query.execute(sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(schema, table)))
            counts[table] = query.fetchone()[0]
            print("doing",table)
    return counts
app = Flask(__name__)
socketio = SocketIO(
    app,
    cors_allowed_origins=["https://deadlock.lexi.tf", "https://lexi.tf", "http://192.168.1.39:5173"],
    async_mode='threading',
)
def accountidormatchid(request):
    id = request.args.get("account_id") or  request.method == "POST" and request.get_json().get("account_id")
    column = "account_id"
    if not id:
        id = request.args.get("match_id") or request.method == "POST" and request.get_json().get("match_id")
        column = "match_id"
    return int(id), column

# @cached(cache=TTLCache(maxsize=1024, ttl=86400))
@app.before_request
def before_request():
    # print("woag")
    # print("request made to",request.base_url)
    pass


@app.route("/search",methods=["POST","GET"])
def search():
    print("searching for",(request.args.get("name") or request.get_json()["name"]).lower())
    querycount = request.method == "POST" and request.get_json().get("querycount")
    if not querycount:
        return searchforplayer((request.args.get("name") or request.get_json()["name"]).lower())
    else:
        return {"querycount":querycount,"data":searchforplayer((request.args.get("name") or request.get_json()["name"]))}
@app.route("/chat",methods=["POST","GET"])
def messages():
    id, column = accountidormatchid(request)
    if not id:
        return {}, 404
    return gething("chat",id,column)
@app.route("/match_ids",methods=["POST","GET"])
def match_ids():
    id, column = accountidormatchid(request)
    if not id:
        return {}, 404
    # print("here")
    # time.sleep(5)
    # print( request.get_json())
    # print(request.headers)
    # print(request.remote_addr)
    # print("e",id,request.get_json().get("limit"),request.get_json().get("offset"))
    now = time.time()
    request.get_json().get("account_id")
    matchids = getmatchids(id,request.get_json().get("limit"),request.get_json().get("offset"))
    print("e",id,request.get_json().get("limit"),request.get_json().get("offset"),time.time() - now,len(matchids))
    # print("here")
    # time.sleep(5)
    return matchids, 200 if matchids else 404

@app.route("/match",methods=["POST","GET"])
def matches():
    id, column = accountidormatchid(request)
    if not id:
        return {}, 404
    return getmatches(id,column)
@app.route("/matchinfo",methods=["POST","GET"])
def getmantchinfo():
    id, column = accountidormatchid(request)
    if not id:
        return {}, 404
    # time.sleep(5)
    # print("here matchinfo")
    return getmatchinfo(id)
@app.route("/items",methods=["POST","GET"])
def items():
    id, column = accountidormatchid(request)
    if not id:
        return {}, 404
    return gething("items",id,column)

@app.route("/events",methods=["POST","GET"])
def events():
    id, column = accountidormatchid(request)
    if not id:
        return {}, 404
    return getevents(id,column=="match_id")

@app.route("/vote",methods=["POST"])
def vote():
    global mylovelyratelimitthing
    # with limiter.limit("1/hour",key_func = ):
    data = request.get_json()
    now = int(time.time())
    data = {**data,"vote_time":now}
    # print(data)
    with lock2: # does this make lucky stall? mhm mhm mhm ipepee no more!
        previous = getpriority(mylovelyratelimitthing,[data["ip"],data["match_id"],data["chat_number"]])
        if previous and  previous["vote_time"] > now - 1800 and previous["cookie"] != data["cookie"]:
            return {"nope":"na"} , 429
        mylovelyratelimitthing.setdefault(data["ip"],{}).setdefault(data["match_id"],{}).setdefault(data["chat_number"],{})
        mylovelyratelimitthing[data["ip"]][data["match_id"]][data["chat_number"]] = data
    # print(mylovelyratelimitthing)
        with querywrapper() as query:
            query.execute("SELECT table_name,column_name FROM information_schema.columns")
            rows = functools.reduce(lambda a,b: {**a,b[0]:[*a.get(b[0],[]),b[1]]}, query.fetchall(),{})
            try:
                query.execute(f"MERGE INTO chat_vote AS existing USING (VALUES ({",".join(["%s"]*len(rows["chat_vote"]))})) AS incoming ({",".join(rows["chat_vote"])}) ON (existing.match_id, existing.chat_number, existing.cookie, existing.type) = (incoming.match_id, incoming.chat_number, incoming.cookie, incoming.type) WHEN MATCHED THEN DELETE WHEN NOT MATCHED THEN INSERT ({",".join(rows["chat_vote"])}) VALUES ({",".join(f'incoming.{column}' for column in rows["chat_vote"])})",list(map(lambda x: data[x],rows["chat_vote"])))
            except:
                pass
            query.execute("SELECT COUNT(*) FROM chat_vote WHERE match_id = %s AND chat_number = %s AND type = %s",(data["match_id"],data["chat_number"],data["type"]))
            output = query.fetchone()[0]
            query.commit()
        socketio.emit("votecountupdate", {
            "match_id": data["match_id"],
            "chat_number": data["chat_number"],
            "type": data["type"],
            "count": output,
            "cookie": hashlib.sha256(data["cookie"].encode("utf-8")).hexdigest(),
            "priorvoteheld": data["priorvoteheld"],
        })
    print("yipeee")
    return {"pants":"pants"}

# I want as many ips
# each rquest cookie induvidually can up and down vote the same thing as maaany times as they like.
# however unique ones on the same ip cannot.
# essentially, a tracker of how large the upvotes caused by one ip or downvotes and if it goes above 1 or smth it panics!
# so:
# if UNIQUE cookie to the first one. AND same ip AND same message, RATE LIMIT.
# so, for each message, for each ip, store the first cookie and delete it after whatever time.

# @app.route("/stats", methods=["POST", "GET"])
# def stats():
#     return (statsc())

@app.route("/playerdetails",methods=["POST","GET"])
def details():
    id, column = accountidormatchid(request)
    # def yeilder():
    #     yield json.dumps(player := searchforplayer(account_id,strict=True)) + "\n"
    #     if not player[0]:
    #         return 
    #     yield json.dumps(gething("chat",account_id))
    # return Response(yeilder(), mimetype="application/x-ndjson")
    return searchforplayer(str(id),strict=True)

@app.route("/recentmatch",methods=["POST","GET"])
def recentmatch():
    id, column = accountidormatchid(request)
    # def yeilder():
    #     yield json.dumps(player := searchforplayer(account_id,strict=True)) + "\n"
    #     if not player[0]:
    #         return 
    #     yield json.dumps(gething("chat",account_id))
    # return Response(yeilder(), mimetype="application/x-ndjson")
    return mostrecentmatch(str(id))

@app.route("/chatmessages",methods=["POST","GET"])
def chatmessage():
    id, column = accountidormatchid(request)
    # def yeilder():
    #     yield json.dumps(player := searchforplayer(account_id,strict=True)) + "\n"
    #     if not player[0]:
    # print("I eat socks")
    #         return 
    #     yield json.dumps(gething("chat",account_id))
    # return Response(yeilder(), mimetype="application/x-ndjson")
    # print(list(gething("chat",str(id),column).keys()))
    # print("eeeeeee")
    # print("w",gething("chat",str(id),column).get(id,[]))
    return gething("chat",str(id),column).get(id,[])

def getnextlucky():
    global nextlucky
    with lock:
        if nextlucky["running"]:
            return
        nextlucky["running"] = True
    with querywrapper() as query:
        # print("Here")
        query.execute("SELECT account_id, matches FROM playermatchcount")
        stuff = query.fetchall()
        # print("here2",len(stuff))
    who = random.choices(stuff,list(map(lambda b: min(b[1],30),stuff)),k=1000-len(nextlucky))
    # print("here3")
    with lock:
        nextlucky["lucky"].extend(list(map(lambda x: x[0],who)))
        nextlucky["running"] = False
getnextlucky()
@app.route("/lucky",methods=["GET"])
def lucky():
    with lock:
        # print(bool(nextlucky["lucky"]),nextlucky["lucky"])
        if len(nextlucky["lucky"]) < 100:
            threading.Thread(target=getnextlucky, daemon=True).start()
        # print("YIPPEEE",nextlucky["lucky"][0])
        return str(nextlucky["lucky"].pop(0)), 200
    # getnextlucky()
    # with lock:
    #     return str(nextlucky["lucky"].pop(0)), 200
    

@app.errorhandler(404)
def not_found(e):
#   print("e",(request.path))
  return "nope",404

# @app.route("/detailedinfo")

# @app.get("/search/stream")
# def search_stream():
#     name = request.args["name"]

#     def updates():
#         yield json.dumps({"type": "started"}) + "\n"
#         for player in searchforplayer(name):
#             time.sleep(1)
#             yield json.dumps({"type": "player", "player": player}) + "\n"
#     # "text/event-stream"
#     return Response(updates(), mimetype="application/x-ndjson")

# @socketio.on("getvote")
# def getvote(match_id,chat_number,cookie):
#     with querywrapper() as query:
#         query.execute("SELECT COUNT(*),type FROM chat_vote, COUNT(CASE WHEN cookie = %s THEN 1 END) > 0 AS has_voted WHERE match_id = %s AND chat_number = %s GROUP BY type",(match_id,chat_number))
    
@socketio.on('getaccountmessages')
def handle_account_messages(account_id, ismatchid,request_id):
    # print(account_id)
    # pass
    # time.sleep(5)
    # print("meow",account_id,ismatchid)
    if not account_id:
        return
    # time.sleep(1)
    print("getting messages for",account_id,ismatchid)
    with querywrapper() as query:
        query.execute("SELECT table_name,column_name FROM information_schema.columns")
        rows = functools.reduce(lambda a,b: {**a,b[0]:[*a.get(b[0],[]),b[1]]}, query.fetchall(),{})
        with ThreadPoolExecutor(max_workers=5) as executor:

            for chatmsg in map(lambda x: x.result() ,as_completed(executor.submit(getvote,y,request.cookies.get("likerid"),request.sid,request_id) for y in  map(lambda x:dict(zip(rows["chat"],x,strict=True)) ,query.stream(f"SELECT {",".join(rows["chat"])} FROM {"chat"} WHERE {ismatchid and "match_id" or "account_id"} = %s",(account_id,))))):
                # threading.Thread(target=getvote,daemon=True,args=(chatmessage,emit,request.cookies.get("likerid")))
                # print("yipee",chatmsg)
                # print(chatmsg)
                pass # am too lazy to remove code. this works ig oh well
            
    emit("accountmsgdone",(request_id))

def getvote(chatmsg,cookie,sid,request_id):
    # print(chatmsg)
    # print(chatmsg)
    # print("cookie",cookie)
    chatmsg["isbad"] = bool(re.search(pattern, chatmsg["text"], re.IGNORECASE))

    with querywrapper() as query:
        query.execute("SELECT COUNT(*),type, COUNT(CASE WHEN cookie = %s THEN 1 END) > 0 AS has_voted FROM chat_vote WHERE match_id = %s AND chat_number = %s GROUP BY type",(cookie,chatmsg["match_id"],chatmsg["chat_number"]))
        chatmsg["votestats"] = dict(map(lambda x: (x[1],{"count":x[0],"liked":cookie and x[2]}),query.fetchall()))
    # return chatmsg
    socketio.emit("acountmsg", (chatmsg,request_id),to=sid)
    socketio.sleep(0)
    # return("yipee")
    # print('yipeee connected')

@socketio.on('connect')
def handle_connect():
    pass
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    pass
    print('Client disconnected')

@socketio.on("*")
def brokey(event, *args):
    print(event, args)
CORS(app, resources={r"/*": {"origins": ["*.lexi.tf","lexi.tf","http://192.168.1.39:5173"] or "*"}}) # hardcoding? IN MY BACKEND???
# serve(app, host="0.0.0.0", port=3440, threads=40, connection_limit=200)  # prod

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=3440, debug=False, allow_unsafe_werkzeug=True)
