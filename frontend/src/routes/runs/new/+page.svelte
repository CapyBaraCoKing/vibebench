<script>
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';

  let error = null;

  onMount(async () => {
    const questId = $page.url.searchParams.get('quest_id');
    if (!questId) {
      error = 'No quest ID provided.';
      return;
    }

    try {
      const response = await fetch('http://127.0.0.1:8000/runs', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        // For now, we'll use a mock loadout. This will be configurable later.
        body: JSON.stringify({ quest_id: questId, loadout_id: 'mock-loadout' }),
      });

      if (!response.ok) {
        throw new Error(`Failed to create run: ${response.statusText}`);
      }

      const run = await response.json();

      // Redirect to the specific run page to start polling
      goto(`/runs/${run.id}`);

    } catch (e) {
      error = e.message;
      console.error(e);
    }
  });
</script>

<svelte:head>
  <title>Starting Run...</title>
</svelte:head>

<main>
  {#if error}
    <div class="error">
      <h2>Could not start run</h2>
      <p>{error}</p>
      <a href="/">Back to Quests</a>
    </div>
  {:else}
    <h1>Starting your Quest...</h1>
    <p>Please wait while we set up the environment.</p>
  {/if}
</main>

<style>
  :global(body) {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
    background-color: #1a1a1a;
    color: #f0f0f0;
    margin: 0;
    padding: 2rem;
  }

  main {
    max-width: 800px;
    margin: 4rem auto;
    text-align: center;
  }

  .error {
    text-align: center;
    padding: 2rem;
    background-color: #402020;
    border: 1px solid #803030;
    border-radius: 8px;
  }

  a {
    color: #a37cff;
  }
</style>