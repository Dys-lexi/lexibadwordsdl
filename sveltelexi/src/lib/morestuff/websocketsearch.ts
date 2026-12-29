import { createStore } from "zustand/vanilla";

import { io, Socket } from "socket.io-client";
import type { chatmessage } from '$lib/morestuff/types';
type wsstore = {
  socket: Socket | null;
  isConnected: boolean;
  count: number;
  mostrecentcount: number;
  matches: match[];
  messages: chatmessage[]
  likerCookieHash: string | null;
  isdone: boolean
  chatRequestId: number;
  connect: () => void;
  disconnect: () => void;
  sendsearch: (query: string) => void;
  getchatmessagesforaccount: (query: number,ismatchid:boolean) => void;
};

type VoteCountUpdate = Pick<chatmessage, 'match_id' | 'chat_number'> & {
  type: keyof chatmessage['votestats'];
  count: number;
  cookie: string;
  priorvoteheld: boolean;
};

type match = {
  n: Array<string>;
  id: string;
  a: string;
  g: number;
};

export const usewsstore = createStore<wsstore>()((set, get) => ({
  socket: null,
  mostrecentcount:-1,
  isConnected: false,
  isConnecting: false,
  count: 0,
  matches: [],
  messages: [],
  likerCookieHash: null,
  isdone: false,
  chatRequestId: 0,
  connect: () => {
    const SOCKETIOURL =
      (import.meta.env.VITE_API_URL && `${window.location.origin}`) ||
      "http://192.168.1.39:3440";
    const SOCKETIOURLpath =
      (import.meta.env.VITE_API_URL && `/api/socket.io/`) || "/socket.io/";

    if (get().socket?.active) return;


    console.log("ws urL", SOCKETIOURL);
    const newSocket = io(SOCKETIOURL, {
      path: SOCKETIOURLpath,
      transports: ['websocket', 'polling']
    });

    newSocket.on("connect", () => {
      console.log("CONNECTED")
      set({ isConnected: true});
    });

    newSocket.on("disconnect", (reason) => {
      console.log("DISCONNECTED", reason);
      set({ isConnected: false});
    });

    newSocket.on("connect_error", (error) => {
      console.log("CONNECTION ERROR", error);
    });

    newSocket.io.on("error", (error) => {
      console.log("IO ERROR", error);
    });

    newSocket.io.on("reconnect", (attempt) => {
      console.log("RECONNECTED after", attempt, "attempts");
    });
    newSocket.on("acountmsg", (data: chatmessage, requestId: number) => {
      if (requestId === get().chatRequestId) {
        set({ messages: [...get().messages, data] });
      }
    });
    newSocket.on("accountmsgdone", ( requestId: number) => {
      if (requestId === get().chatRequestId) {
        set({ isdone: true });
      }
    });
    newSocket.on("votecountupdate", (data: VoteCountUpdate) => {
      set((state) => {
        const isOwnVote = state.likerCookieHash === data.cookie;
        let found = false;
        const messages = state.messages.map((message) => {
          if (message.match_id !== data.match_id || message.chat_number !== data.chat_number) {
            return message;
          }

          found = true;
          return {
            ...message,
            votestats: {
              ...message.votestats,
              [data.type]: {
                count: data.count,
                liked: isOwnVote ? !data.priorvoteheld : (message.votestats[data.type]?.liked ?? false)
              }
            }
          };
        });
        return found ? { messages } : state;
      });
    });
    newSocket.on("m", async (data) => {

      if (get().mostrecentcount < data[0]) {
        set({ matches: data[1], mostrecentcount: data[0]});
      }
    });
    // console.log("pants")
    set({ socket: newSocket });
  },

  disconnect: () => {
    get().socket?.disconnect();
    set({ socket: null, isConnected: false });
  },
  getchatmessagesforaccount: (accountId: number,ismatchid:boolean) => {
    const requestId = get().chatRequestId + 1;
    set({ chatRequestId: requestId, messages: [], isdone: false });
    get().socket?.emit("getaccountmessages", accountId, ismatchid,requestId);
  },
  sendsearch: (query: string) => {
    set({ count: get().count + 1 });
    if (query.startsWith("https://steamcommunity.com/") && false) {
      set({ matches: [{ n:["URL search"],id:"pants",g:0,a:"https://store.steampowered.com/favicon.ico"}] });
    }
    else if (query.length > 0) {
      get().socket?.emit("s", [query,get().count]);

    }
    else {
       get().socket?.emit("n",get().count);
      //  set({ matches: [] });
    }
     
  },
}));
