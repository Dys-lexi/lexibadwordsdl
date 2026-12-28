<script module lang="ts">
	import './chat-message.css';
	import type { matchdata } from './types';
	import ionLogo from '$lib/images/ion_cropped_croppedsmall.png';
	import legionLogo from '$lib/images/legion_cropped_croppedsmall.png';
	import northstarLogo from '$lib/images/northstar2_cropped_croppedsmall.png';
	import roninLogo from '$lib/images/ronin2_cropped_croppedsmall.png';
	import scorchLogo from '$lib/images/scorch2_cropped_croppedsmall.png';
	import toneLogo from '$lib/images/tone2_cropped_croppedsmall.png';
	import demomanLogo from '$lib/images/demoman.png';
	import engineerLogo from '$lib/images/engineer.png';
	import heavyweaponsLogo from '$lib/images/heavyweapons.png';
	import medicLogo from '$lib/images/medic.png';
	import pyroLogo from '$lib/images/pyro.png';
	import scoutLogo from '$lib/images/scout.png';
	import sniperLogo from '$lib/images/sniper.png';
	import soldierLogo from '$lib/images/soldier.png';
	import spyLogo from '$lib/images/spy.png';

	import abramsLogo from '$lib/images/abrams_bg_psd.png';
	import artistLogo from '$lib/images/artist_bg_psd.png';
	import astroLogo from '$lib/images/astro_bg_psd.png';
	import babaLogo from '$lib/images/baba_bg_psd.png';
	import bebopLogo from '$lib/images/bebop_bg_psd.png';
	import billyLogo from '$lib/images/billy_bg_psd.png';
	import calicoLogo from '$lib/images/calico_bg_psd.png';
	import chessmasterLogo from '$lib/images/chessmaster_bg_psd.png';
	import deadpackLogo from '$lib/images/deadpack_bg_psd.png';
	import doormanLogo from '$lib/images/doorman_bg_psd.png';
	import drifterLogo from '$lib/images/drifter_bg_psd.png';
	import dynamoLogo from '$lib/images/dynamo_bg_psd.png';
	import familiarLogo from '$lib/images/familiar_bg_psd.png';
	import fencerLogo from '$lib/images/fencer_bg_psd.png';
	import geistLogo from '$lib/images/geist_bg_psd.png';
	import genericLogo from '$lib/images/generic_bg_psd.png';
	import greyTalonLogo from '$lib/images/grey_talon_bg_psd.png';
	import hazeLogo from '$lib/images/haze_bg_psd.png';
	import infernusLogo from '$lib/images/infernus_bg_psd.png';
	import ivyLogo from '$lib/images/ivy_bg_psd.png';
	import kelvinLogo from '$lib/images/kelvin_bg_psd.png';
	import krillLogo from '$lib/images/krill_bg_psd.png';
	import lashLogo from '$lib/images/lash_bg_psd.png';
	import magicianLogo from '$lib/images/magician_bg_psd.png';
	import mcginnisLogo from '$lib/images/mcginnis_bg_psd.png';
	import minaLogo from '$lib/images/mina_bg_psd.png';
	import mirageLogo from '$lib/images/mirage_bg_psd.png';
	import necroLogo from '$lib/images/necro_bg_psd.png';
	import nurseLogo from '$lib/images/nurse_bg_psd.png';
	import paradoxLogo from '$lib/images/paradox_bg_psd.png';
	import patienceLogo from '$lib/images/patience_bg_psd.png';
	import pocketLogo from '$lib/images/pocket_bg_psd.png';
	import priestLogo from '$lib/images/priest_bg_psd.png';
	import ratkingLogo from '$lib/images/ratking_bg_psd.png';
	import sevenLogo from '$lib/images/seven_bg_psd.png';
	import shivLogo from '$lib/images/shiv_bg_psd.png';
	import unicornLogo from '$lib/images/unicorn_bg_psd.png';
	import victorLogo from '$lib/images/victor_bg_psd.png';
	import vindictaLogo from '$lib/images/vindicta_bg_psd.png';
	import viscousLogo from '$lib/images/viscous_bg_psd.png';
	import vyperLogo from '$lib/images/vyper_bg_psd.png';
	import wardenLogo from '$lib/images/warden_bg_psd.png';
	import werewolfLogo from '$lib/images/werewolf_bg_psd.png';
	import wraithLogo from '$lib/images/wraith_bg_psd.png';
	import yamatoLogo from '$lib/images/yamato_bg_psd.png';
	import hiddenking from '$lib/images/nav_icon_team1_png.png';
	import archmother from '$lib/images/nav_icon_team2_png.png';
	import happyMask from '$lib/images/happymask.svg';
	// import copylogo from "$lib/images/copy.svg";

	const voteArrowInterior =
		'M2.989 9.179H7.84v5.731c0 1.13.81 2.163 1.934 2.278a2.163 2.163 0 002.386-2.15V9.179h4.851L10 2.163 2.989 9.179Z';

	export { ClassLogo, Logo, copy, lucky, deadLogo, arrow, team3, team2,archorhidden };
	export { ChatMessage, VoteIcon };

	export const defaultmatch: matchdata = {
		duration_s: 512,
		game_mode: 'StreetBrawl',
		match_mode: 'Unranked',
		players: {
			'0': {
				account_id: 0,
				assists: 1,
				class: 'hero_forge',
				class_id: 59,
				deaths: 3,
				kills: 0,
				lobby_team: 0,
				personaname: '0',
				player_slot: 4,
				team: 5,
				uid: 0
			}
		},
		teams: {
			'2': {
				assists: 2,
				deaths: 11,
				kills: 1,
				lobby_team: 0,
				player_count: 4,
				score: 0,
				souls: 89600,
				team: 2
			},
			'3': {
				assists: 33,
				deaths: 1,
				kills: 11,
				lobby_team: 1,
				player_count: 4,
				score: 3,
				souls: 89600,
				team: 3
			}
		},
		unix: 0,
		winning_team: 3
	};

	export const deadlockLogos = [
		abramsLogo,
		artistLogo,
		astroLogo,
		babaLogo,
		bebopLogo,
		billyLogo,
		calicoLogo,
		chessmasterLogo,
		deadpackLogo,
		doormanLogo,
		drifterLogo,
		dynamoLogo,
		familiarLogo,
		fencerLogo,
		geistLogo,
		genericLogo,
		greyTalonLogo,
		hazeLogo,
		infernusLogo,
		ivyLogo,
		kelvinLogo,
		krillLogo,
		lashLogo,
		magicianLogo,
		mcginnisLogo,
		minaLogo,
		mirageLogo,
		necroLogo,
		nurseLogo,
		paradoxLogo,
		patienceLogo,
		pocketLogo,
		priestLogo,
		ratkingLogo,
		sevenLogo,
		shivLogo,
		unicornLogo,
		victorLogo,
		vindictaLogo,
		viscousLogo,
		vyperLogo,
		wardenLogo,
		werewolfLogo,
		wraithLogo,
		yamatoLogo
	] as const;

	const logos = [ionLogo, toneLogo, legionLogo, scorchLogo, roninLogo, northstarLogo] as const;
	const fallbackLogo = logos[0];
	const classLogos = {
		demoman: demomanLogo,
		engineer: engineerLogo,
		heavyweapons: heavyweaponsLogo,
		medic: medicLogo,
		pyro: pyroLogo,
		scout: scoutLogo,
		sniper: sniperLogo,
		soldier: soldierLogo,
		spy: spyLogo
	} as const;
</script>

{#snippet ChatMessage(message: string, allchat = false, classid: number )}
	
  
  <div class = "littleiconthingyitsocool">
  	  <dl-hero-minimap-icon hero-id={classid} no-hover-scale={true} class="deadlockchaticon" ></dl-hero-minimap-icon>
  		 <!--  -->
		   <span class="deadlock-chat" class:allchat>{message}</span>
</div>

     
	

  
	
{/snippet}

{#snippet Logo(randomnumber = Math.floor(Math.random() * 1000))}
	<div>
		<a href="/">
			<img src={logos[randomnumber % logos.length]} height={64} width={64} alt="" />
		</a>
	</div>
{/snippet}

{#snippet archorhidden(team=1)}
	
		
			<img src={team==2 && hiddenking || archmother} class = {`wowiearchmotherlogohiddneking ${team == 1 && "archmother"}`} style="height: 100%; width: 100%; object-fit:contain" alt="" />
	
	
{/snippet}

{#snippet deadLogo(randomnumber = Math.floor(Math.random() * 1000))}
	<div>
		<a href="/">
			<img src={logos[randomnumber % logos.length]} height={64} width={'auto'} alt="" />
		</a>
	</div>
{/snippet}

{#snippet ClassLogo(name: string)}
	{@const logo = classLogos[name.replace(/\.png$/, '').toLowerCase() as keyof typeof classLogos]}
	{#if logo}
		<img
			style="height: 100%; width: 100%; object-fit:contain"
			src={logo}
			height={64}
			width={64}
			alt={name.replace(/\.png$/, '')}
		/>
	{/if}
{/snippet}

{#snippet copy()}
	<svg
		stroke="rgba(170,170,170,1)"
		style="max-height:100%"
		xmlns="http://www.w3.org/2000/svg"
		width="24"
		height="24"
		viewBox="0 0 24 24"
		fill="none"
		stroke-width="2"
		stroke-linecap="round"
		stroke-linejoin="round"
		class="lucide lucide-copy-icon lucide-copy"
		><rect width="14" height="14" x="8" y="8" rx="2" ry="2" /><path
			d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"
		/></svg
	>
{/snippet}

{#snippet lucky()}
	<svg
		fill="rgba(170,170,170,1)"
		xmlns="http://www.w3.org/2000/svg"
		height="100%"
		viewBox="0 -960 960 960"
		width="24px"
		><path
			d="M342.5-257.5Q360-275 360-300t-17.5-42.5Q325-360 300-360t-42.5 17.5Q240-325 240-300t17.5 42.5Q275-240 300-240t42.5-17.5Zm0-360Q360-635 360-660t-17.5-42.5Q325-720 300-720t-42.5 17.5Q240-685 240-660t17.5 42.5Q275-600 300-600t42.5-17.5Zm180 180Q540-455 540-480t-17.5-42.5Q505-540 480-540t-42.5 17.5Q420-505 420-480t17.5 42.5Q455-420 480-420t42.5-17.5Zm180 180Q720-275 720-300t-17.5-42.5Q685-360 660-360t-42.5 17.5Q600-325 600-300t17.5 42.5Q635-240 660-240t42.5-17.5Zm0-360Q720-635 720-660t-17.5-42.5Q685-720 660-720t-42.5 17.5Q600-685 600-660t17.5 42.5Q635-600 660-600t42.5-17.5ZM200-120q-33 0-56.5-23.5T120-200v-560q0-33 23.5-56.5T200-840h560q33 0 56.5 23.5T840-760v560q0 33-23.5 56.5T760-120H200Zm0-80h560v-560H200v560Zm0-560v560-560Z"
		/></svg
	>
{/snippet}
{#snippet arrow()}
	#<svg
		width="217"
		height="201"
		viewBox="0 0 217 201"
		fill="none"
		xmlns="http://www.w3.org/2000/svg"
	>
		<path
			d="M117.604 200.096L92.0545 174.387L147.48 118.241L0.713455 118.241L0.713455 81.9502L147.48 81.9502L92.0545 25.8048L117.604 0.0957046L216.098 100.096L117.604 200.096Z"
			fill="white"
		/>
	</svg>{/snippet}
{#snippet VoteIcon(type: 'up' | 'down' | 'happy', fill = 'currentColor')}
	<svg
		width="100%"
		height="100%"
		viewBox={type === 'happy' ? '0 0 24 24' : '0 0 20 19'}
		aria-hidden="true"
		xmlns="http://www.w3.org/2000/svg"
		style="display: block; min-width: 0"
	>
		{#if type === 'happy'}
			<!-- The inner contour of the face outline in happymask.svg. -->
			<path
				{fill}
				d="M4.19203 3.40713C4.34577 3.2769 4.57647 3.18243 5.11876 3.19554C5.682 3.20914 6.43066 3.33211 7.5343 3.51605L8.66226 3.70404C10.2329 3.96585 11.11 4.11205 12 4.11205C12.89 4.11205 13.7671 3.96585 15.3377 3.70404L16.4657 3.51604C17.5693 3.33211 18.318 3.20914 18.8813 3.19554C19.4235 3.18243 19.6542 3.2769 19.808 3.40713C19.9618 3.53747 20.0929 3.7494 20.1691 4.2858C20.2482 4.84308 20.25 5.60098 20.25 6.71887V12C20.25 17.0165 16.3958 19.495 13.8079 20.5959C13.4367 20.7538 13.2212 20.8437 12.981 20.9035C12.7511 20.9608 12.4711 20.9964 12 20.9964C11.5289 20.9964 11.2489 20.9608 11.019 20.9035C10.7788 20.8437 10.5633 20.7538 10.1921 20.5959C7.6042 19.495 3.75 17.0165 3.75 12V6.71887C3.75 5.60098 3.7518 4.84308 3.83096 4.2858C3.90715 3.7494 4.03818 3.53747 4.19203 3.40713Z"
			/>
			<image href={happyMask} width="24" height="24" style:filter="brightness(0)" />
		{:else}
			<g transform={type === 'down' ? 'rotate(180 10 9.5)' : undefined}>
				<path d={voteArrowInterior} {fill} />
				<path
					fill="rgb(0,0,0)"
					fill-rule="evenodd"
					d={'M10 19a3.966 3.966 0 01-3.96-3.962V10.98H2.838a1.731 1.731 0 01-1.605-1.073 1.734 1.734 0 01.377-1.895L9.364.254a.925.925 0 011.272 0l7.754 7.759c.498.499.646 1.242.376 1.894-.27.652-.9 1.073-1.605 1.073h-3.202v4.058A3.965 3.965 0 019.999 19H10Z' +
						voteArrowInterior}
				/>
			</g>
		{/if}
	</svg>
{/snippet}
{#snippet team2()}
	<svg width="96" height="100" viewBox="0 0 96 100" fill="none" xmlns="http://www.w3.org/2000/svg">
		<path
			d="M47.5547 0L58.3703 16.713L76.944 9.54915L75.8703 29.4275L95.1075 34.5491L82.5547 50L95.1075 65.4509L75.8703 70.5725L76.944 90.4509L58.3703 83.287L47.5547 100L36.7391 83.287L18.1654 90.4509L19.2391 70.5725L0.00186157 65.4509L12.5547 50L0.00186157 34.5491L19.2391 29.4275L18.1654 9.54915L36.7391 16.713L47.5547 0Z"
			fill="#4365A8"
		/>
	</svg>{/snippet}
{#snippet team3()}
	<svg width="96" height="100" viewBox="0 0 96 100" fill="none" xmlns="http://www.w3.org/2000/svg">
		<path
			d="M47.5547 0L58.3703 16.713L76.944 9.54915L75.8703 29.4275L95.1075 34.5491L82.5547 50L95.1075 65.4509L75.8703 70.5725L76.944 90.4509L58.3703 83.287L47.5547 100L36.7391 83.287L18.1654 90.4509L19.2391 70.5725L0.00186157 65.4509L12.5547 50L0.00186157 34.5491L19.2391 29.4275L18.1654 9.54915L36.7391 16.713L47.5547 0Z"
			fill="#CB810C"
		/>
	</svg>
{/snippet}
