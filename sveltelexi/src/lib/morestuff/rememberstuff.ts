// export type message = {
//     liked: number,
//     chat_number: number,
//     match_id: number
// }


// // import Dexie, { type Table } from 'dexie';

// //  class messages extends Dexie {

// //     video!: Table<message>;

// //     constructor() {
// //         super('dbsie.db');
// //         this.version(1).stores({
// //             message: '&name, watched, liked',
// //         });
// //     }
// // }
// //   export const videodb = new messages();

// import { Dexie, type EntityTable } from "dexie"


// const db = new Dexie("messagelikes") as Dexie & {
//   messages: EntityTable<message>
// }

// db.version(1).stores({
//   messages: "[chat_number+match_id]", // primary key "id" (for the runtime!)
// })

// export { db }