<script lang="ts">
	import { page } from '$app/state';
	import { metadata, pullinfo } from '$lib/remote/data.remote';
    	import { usewsstore } from '$lib/morestuff/websocketsearch';
	import type { chatmessage, matchdata } from '$lib/morestuff/types';
	import Profile from '$lib/morestuff/profile.svelte';
	import { createSubscriber } from 'svelte/reactivity';

	let match_id = $derived(parseInt((page.params.userid ??= '')));
	const account_id = $derived(parseInt(page.url.searchParams.get('account_id') ?? ""));
	const matchinfo = $derived(await metadata(match_id));
    	const chatmessages = $derived(await pullinfo({
			queryparam: match_id,
			querycolumn: 'match_id',
			querytable: 'chatmessages'
		}))
    // console.log(chatmessages)

</script>

{JSON.stringify(chatmessages)}
{JSON.stringify(matchinfo)}