<script lang="ts">
  import { goto } from '$app/navigation';
  import CardImage from '$lib/components/CardImage.svelte';
  import IconLinkBar from '$lib/components/IconLinkBar.svelte';
  import JiraPersonalTask from '$lib/components/Jira/JiraPersonalTask.svelte';
  import { auth } from '$lib/stores/auth';
  import { jiraControl } from '$lib/stores/jiraControl';

  let user: any = null;
  let isAuthed = false;
  $: user = $auth.user;
  $: isAuthed = $auth.isAuthed;
  
   const redirect = (route : string) => {
    if (route === 'JiraBoard') {
      if (!$jiraControl.loaded || !$jiraControl.enabled) return;
      goto('/JiraBoard', { state: { route } });
      return;
    }
    if (user?.is_superuser && route !== 'trasferte'){goto(`/preMenu`, {state : {route}});}
    else{goto(`/${route}`, {state : {route}});}
  }
  function toLogin(){ goto('/login'); }
</script>


<main class="flex flex-col justify-center items-center max-w-3xl mx-auto">
<img src="/logo2.png" alt="logo1" class="justify-center">
{#if isAuthed}
  <p  class="font-infinity tracking-[3px]">Buongiorno, {user?.nome}</p>
{:else}
  <p>Non sei autenticato.</p>
  <button onclick={toLogin}>Vai al login</button>
{/if}

<div class="w-full flex justify-center gap-4 p-4">
  <CardImage
    caption="Accedi all'area delle trasferte"
    alt="trasferte"
    on:click = {()=>{redirect('trasferte')}}
    imageSrc="/trasferte.png"
       />
  {#if $jiraControl.loaded && $jiraControl.enabled}
    <CardImage
      caption="Accedi all'area delle task"
      alt="Task"
      on:click = {()=>{redirect('JiraBoard')}}
      imageSrc="/business.png"
      />
  {/if}
  <CardImage
    caption="Accedi all'area delle presenze"
    alt="presenze"
    on:click = {()=>{redirect('Presenze')}}
    imageSrc="/presence.png"
     />
   
</div>
<div >
  <IconLinkBar></IconLinkBar>
</div>
{#if isAuthed && $jiraControl.loaded && $jiraControl.enabled}
  <JiraPersonalTask />
{/if}
</main>


