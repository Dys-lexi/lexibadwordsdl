import * as v from 'valibot';

export type Userdetails = {
    currentusername: string
    nonowords: Array<Badmessage>
    avatar: string
    frame?: string
    steam64: string
    playedwith: Array<playedwithitem>
    biggestplayedwith: number
    totalplayedwith: number
    badwords: number
    logs: number
    aliases: Array<string>
    stats: Array<string>
    mostrecentmatchtimestamp: number

};

export type Aliases = Array<Alias>

export type Alias = {
    name: string
    firstseen: number
    lastseen: number
    firstlog: number
    lastlog: number
}

export type Badmessage = {
    matchid: number
    message: string
    timestamp: number
    name: string
    index?: number
    team?: string,
    original?: boolean
    classes?: Array<classstat>
    
}

export type classstat = {
    class: string
    time: number
}

export type ProfileResponse = {
    avatar: string | null
    badwords: number
    currentusername: string
    frame: string | null
    mostrecentmatchtimestamp: number
    stats: {
        aliases: string
        badwords: string
        logs: string
    }
    steam64: string
}

export type BadWordsResponse = {
    nonowords: Array<Badmessage>
}

export type playedwithitem = {
    commonmatches: number
    currentusername: string
    avatar: string | null
    frame: string | null
    backupusername?: string
    steam64: string

}

export type PlayedWithResponse = {
    playedwith: Array<playedwithitem>
    biggestplayedwith: number
    totalplayedwith: number
}


export const Playerdeadlock = v.object({
    account_id: v.number(),
    personaname: v.string(),
    avatar: v.nullish(v.string()),
    match_count: v.nullish(v.number()),
    profileurl: v.nullish(v.string()),
    uid: v.nullish(v.number()),
    player_slot: v.nullish(v.number()),
    team: v.nullish(v.number()),
    lobby_team: v.nullish(v.number()),
    class: v.nullish(v.string()),
    class_id: v.nullish(v.number()),
    kills: v.nullish(v.number()),
    deaths: v.nullish(v.number()),
    assists: v.nullish(v.number())
});

export type Playerdeadlock = v.InferOutput<typeof Playerdeadlock>;

export type matchdata = {
    duration_s: number | null
    game_mode: string | null
    match_mode: string | null
    players: Record<string, Playerdeadlock>
    teams: Record<number,{
        team: number
        lobby_team: number
        player_count: number
        kills: number | null
        deaths: number | null
        assists: number | null
        score: number | null
        souls: number | null
    }>
    unix: number | null
    winning_team: number | null
}

export type Votestats = {
    count: number,
    liked: boolean,
}

export type chatmessage = {
      account_id: number,
      all_chat: boolean,
      assists: number,
      chat_number: number,
      deaths: number,
      game_time: number,
      kills: number,
      match_id: number,
      souls: number,
      text: string,
      tick: number,
      isbad: boolean,
      votestats: Record<'up' | 'down' | 'happy',Votestats>
}
export type mutualmatches = {
    mate_id: number,
    wins: number,
    matches_played: number,
    matches: Array<number>
}

export type Stats = Record<string,number>
