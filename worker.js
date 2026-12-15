export default {
  async fetch(request, env) {
    return env.ASSETS.fetch(request);
  },

  async scheduled(controller, env, _ctx) {
    const owner = env.GITHUB_OWNER || "beimoyayaya";
    const repo = env.GITHUB_REPO || "morning-briefing";
    const workflowFile = env.GITHUB_WORKFLOW_FILE || "daily-briefing.yml";
    const ref = env.GITHUB_REF || "main";
    const token = (env.GITHUB_DISPATCH_TOKEN || "").trim();

    if (!token) {
      console.error(
        JSON.stringify({
          level: "error",
          event: "missing_dispatch_token",
          cron: controller.cron,
          message: "Missing Cloudflare Worker secret: GITHUB_DISPATCH_TOKEN",
        })
      );
      throw new Error("Missing Cloudflare Worker secret: GITHUB_DISPATCH_TOKEN");
    }

    const url = `https://api.github.com/repos/${owner}/${repo}/actions/workflows/${workflowFile}/dispatches`;
    const resp = await fetch(url, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "morning-briefing-cron-worker/1.0",
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        ref,
        inputs: {
          skip_if_exists: "true",
        },
      }),
    });

    if (!resp.ok) {
      const detail = (await resp.text()).slice(0, 500);
      console.error(
        JSON.stringify({
          level: "error",
          event: "workflow_dispatch_failed",
          cron: controller.cron,
          status: resp.status,
          detail,
        })
      );
      throw new Error(`GitHub workflow_dispatch failed with HTTP ${resp.status}: ${detail}`);
    }

    await resp.body?.cancel();
    console.log(
      JSON.stringify({
        level: "info",
        event: "workflow_dispatched",
        cron: controller.cron,
        scheduledTime: new Date(controller.scheduledTime).toISOString(),
        workflow: `${owner}/${repo}/${workflowFile}@${ref}`,
        status: resp.status,
      })
    );
  },
};
