<script>
  import { onMount } from 'svelte';
  import Spinner from '$lib/Spinner.svelte';

  /** @type {import('./$types').PageData} */
  let quests = [];
  let error = null;
  let isLoading = true;

  onMount(async () => {
    try {
      // In a real app, the base URL would come from an environment variable.
      const response = await fetch('http://127.0.0.1:8000/quests');
      if (!response.ok) {
        throw new Error(`Failed to fetch quests: ${response.statusText}`);
      }
      quests = await response.json();
    } catch (e) {
      error = e.message;
      console.error(e);
    } finally {
      isLoading = false;
    }
  });
</script>

<svelte:head>
  <title>VibeBench - Select a Quest</title>
</svelte:head>

<main>
  <header>
    <h1>VibeBench</h1>
    <p>The Builder's Proving Ground. Select a quest to begin.</p>
  </header>

  {#if error}
    <div class="error">
      <h2>Could not load quests</h2>
      <p>{error}</p>
    </div>
  {:else if isLoading}
    <Spinner />
  {:else if quests.length === 0}
    <p>No quests found.</p>
  {:else}
    <div class="quest-list">
      {#each quests as quest (quest.id)}
        <div class="quest-card">
          <h2>{quest.title}</h2>
          <p>{quest.description}</p>
          <div class="actions">
            <a href={`/quests/${quest.id}`} class="run-button">View Details</a>
          </div>
        </div>
      {/each}
    </div>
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
    margin: 0 auto;
  }

  header {
    text-align: center;
    margin-bottom: 3rem;
  }

  header h1 {
    font-size: 2.5rem;
    color: #a37cff;
  }

  .quest-list {
    display: grid;
    gap: 1.5rem;
  }

  .quest-card {
    background-color: #2a2a2a;
    border: 1px solid #444;
    border-radius: 8px;
    padding: 1.5rem;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
  }

  .quest-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  }

  .quest-card h2 {
    margin-top: 0;
    font-size: 1.5rem;
    color: #c5a9ff;
  }

  .quest-card p {
    color: #ccc;
    line-height: 1.6;
  }

  .actions {
    margin-top: 1.5rem;
    text-align: right;
  }

  .run-button {
    display: inline-block;
    background-color: #8a5cff;
    color: white;
    padding: 0.75rem 1.5rem;
    border-radius: 5px;
    text-decoration: none;
    font-weight: bold;
    transition: background-color 0.2s ease;
  }

  .run-button:hover {
    background-color: #a37cff;
  }

  .error {
    text-align: center;
    padding: 2rem;
    background-color: #402020;
    border: 1px solid #803030;
    border-radius: 8px;
  }
</style>