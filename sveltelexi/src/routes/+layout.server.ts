
import { setLikerCookie } from '$lib/liker-cookie.server';
import { API_URL } from "$lib/morestuff/config";
import type { LayoutServerLoad } from './$types';
import type { temp as Temp } from "./types.ts";


async function getTemp(
	f: (input: RequestInfo, init?: RequestInit) => Promise<Response>
): Promise<Temp> {
	try {
		const response = await f(`${API_URL}/temp`, { method: "GET" });
			const stuff = await response.json()
		return {
			statuscode: response.status,
			temp: (stuff).temp,
			lastupdate: (stuff).lastupdate
		};
	} catch {
		return {
			statuscode: 500,
			temp: 0
		};
	}
}

export const load: LayoutServerLoad = async ({ fetch, cookies, setHeaders }) => {
	const likerId = cookies.get('likerid') ?? setLikerCookie(cookies);
	const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(likerId));
	const likerCookieHash = Array.from(new Uint8Array(digest), (byte) =>
		byte.toString(16).padStart(2, '0')
	).join('');
	setHeaders({ 'cache-control': 'private, no-store' });
	return {
		likerCookieHash,
		temp: getTemp(fetch),
		randomnumber: Math.floor(Math.random() * 1000)
	};
};
