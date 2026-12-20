// https://vike.dev/data

// import type { PageContextServer } from "vike/types";
// import { useConfig } from "vike-react/useConfig";
import type { Userdetails } from '$lib/morestuff/types';
import { API_URL } from '$lib/morestuff/config';
import type { LayoutServerLoad } from './$types';
import { getmatchids,search,pullinfo } from '$lib/remote/data.remote';

export const load: LayoutServerLoad = async ({ params, fetch, url, cookies }) => {
	// console.log("wqdqwd",params.userid)
	// console.log(params)
	// console.log(url.searchParams)

	const matchParams = {
		account_id: parseInt(decodeURIComponent(params.userid)),
		offset: 0,
		limit: 0
	};
	if (cookies.get('client')) {
		console.log(decodeURIComponent(params.userid))
		return { uid: decodeURIComponent(params.userid), profile:  pullinfo({queryparam: parseInt(decodeURIComponent(params.userid)),querycolumn:"account_id",querytable:"playerdetails"}), match_ids: getmatchids({ ...matchParams,limit:80 }), more_match_ids:getmatchids({ ...matchParams,offset:80,limit:0 }) , promise: true }
		
	}
		return   {uid: decodeURIComponent(params.userid), profile: await pullinfo({queryparam: parseInt(decodeURIComponent(params.userid)),querycolumn:"account_id",querytable:"playerdetails"}), match_ids:  await getmatchids(matchParams),promise:false}

	
};
