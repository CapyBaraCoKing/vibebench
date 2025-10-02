<script>
  import { onMount, onDestroy } from 'svelte';
  import { page } from '$app/stores';

  /** @type {import('./$types').PageData} */
  let runData = null;
  let error = null;
  let pollingInterval;

  const runId = $page.params.run_id;

  async function fetchRunStatus() {
    try {
      const response = await fetch(`http://127.0.0.1:8000/runs/${runId}`);
      if (!response.ok) {
        throw new Error(`Failed to fetch run status: ${response.statusText}`);
      }
      const data = await response.json();
      runData = data;

      // Stop polling if the run is complete
      if (data.run.status === 'success' || data.run.status === 'failed') {
        clearInterval(pollingInterval);
      }
    } catch (e) {
      error = e.message;
      console.error(e);
      clearInterval(pollingInterval);
    }
  }

  onMount(() => {
    fetchRunStatus(); // Fetch immediately on load
    pollingInterval = setInterval(fetchRunStatus, 2000); // Poll every 2 seconds
  });

  onDestroy(() => {
    // Clean up the interval when the component is destroyed
    if (pollingInterval) {
      clearInterval(pollingInterval);
    }
  });
</script>

<svelte:head>
  <title>VibeBench - Run {runData ? runData.run.quest_id : ''}</title>
</svelte:head>

<main>
  <a href="/" class="back-link">&larr; Back to Quests</a>

  {#if error}
    <div class="error">
      <h2>Could not load run data</h2>
      <p>{error}</p>
    </div>
  {:else if !runData}
    <div class="status-card pending">
      <h2>Loading Run...</h2>
      <p>Fetching data for run ID: {runId}</p>
    </div>
  {:else}
    <div class="status-card {runData.run.status}">
      <h2>Quest: {runData.run.quest_id}</h2>
      <p class="status-text">Status: <span>{runData.run.status}</span></p>
    </div>

    {#if runData.run.status === 'success' || runData.run.status === 'failed'}
      <div class="scorecard">
        <h3>Scorecard</h3>
        {#if runData.result}
          <ul>
            <li><strong>Execution Time:</strong> {runData.result.metrics.execution_ms} ms</li>
            <li><strong>Validator Exit Code:</strong> {runData.result.metrics.validator_exit_code}</li>
          </ul>
        {:else}
          <p>Result data is not available.</p>
        {/if}
      </div>
    {/if}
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

  .back-link {
    color: #a37cff;
    text-decoration: none;
    margin-bottom: 2rem;
    display: inline-block;
  }

  .status-card {
    padding: 2rem;
    border-radius: 8px;
    text-align: center;
    margin-bottom: 2rem;
    border: 1px solid;
  }

  .status-card.pending, .status-card.running {
    background-color: #2c2c2c;
    border-color: #555;
  }
  .status-card.success {
    background-color: #1e3a2b;
    border-color: #3c7649;
  }
  .status-card.failed {
    background-color: #402020;
    border-color: #803030;
  }

  .status-text span {
    font-weight: bold;
    text-transform: uppercase;
  }

  .scorecard {
    background-color: #2a2a2a;
    border: 1px solid #444;
    border-radius: 8px;
    padding: 1.5rem;
  }

  .scorecard h3 {
    margin-top: 0;
    color: #c5a9ff;
    border-bottom: 1px solid #444;
    padding-bottom: 0.5rem;
  }

  .scorecard ul {
    list-style: none;
    padding: 0;
  }

  .scorecard li {
    padding: 0.5rem 0;
  }
</style>