import { dev } from '$app/environment';
import type { Cookies } from '@sveltejs/kit';

export function setLikerCookie(cookies: Cookies, likerId: string = crypto.randomUUID()) {
	cookies.set('likerid', likerId, {
		path: '/',
		httpOnly: true,
		secure: !dev,
		sameSite: 'strict',
		maxAge: 86400 * 365
	});
	return likerId;
}
