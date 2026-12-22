window.GAMMADESK_DATA = {
 "generated_at": "2026-12-22T10:19:02Z",
 "network": "finney",
 "snapshot": {
  "block": 9777487,
  "scanned_at": "2026-12-22T10:11:42Z",
  "subnet_count": 143,
  "service_count": 32,
  "tao_usd_price": {
   "oracle": "5G1tkR8SckuTi6r3EVqAkZQ8X5uhjj9vyVFroLyDdQDrhM24",
   "accepted_usd": 165.949918921,
   "feed_usd": 165.993725925,
   "fed_at": 9777485,
   "blocks_since_last_feed": 4
  }
 },
 "services": [
  {
   "netuid": 4,
   "subnet_name": "Targon",
   "service_name": "Targon",
   "service_hotkey": "5ERJLYPFSqWb7pv2NF64AnGjz5dL6DmJrsQ9WjiWy7ANrsJ8",
   "manifest_url": "https://targon.com/bittensor/gamma.json",
   "manifest_final_url": "https://targon.com/bittensor/gamma.json",
   "description": "Rent confidential GPUs on Targon with SN4 gamma. Spend gamma at this service from a hotkey to credit that hotkey's account ($1 per gamma), then call the API with btauth/1 requests signed by the same h",
   "category": "compute",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://targon.com/bittensor/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.targon.com/tha/v3/me/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.targon.com/tha/v3/me/balance",
   "pricing_url": null,
   "docs_url": "https://docs.targon.com/guides/how-to-pay#gamma",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:07Z",
   "owner_flag": false
  },
  {
   "netuid": 19,
   "subnet_name": "blockmachine",
   "service_name": "blockmachine",
   "service_hotkey": "5F74XGivtcYHShWybigRAuqFzdUqp4XxwK6G29rsfT6WNBDs",
   "manifest_url": "https://blockmachine.io/services.json",
   "manifest_final_url": "https://blockmachine.io/services.json",
   "description": "Paid JSON-RPC services on Bittensor Subnet 19. Unsigned POST / calls without an API key are served on the free tier and are not Gamma-paid.",
   "category": "compute",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://blockmachine.io/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://rpc.blockmachine.io/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://rpc.blockmachine.io/gamma/balance",
   "pricing_url": "https://blockmachine.io/pricing.json",
   "docs_url": "https://blockmachine.io/llms.txt",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:07Z",
   "owner_flag": true
  },
  {
   "netuid": 22,
   "subnet_name": "Desearch",
   "service_name": "Desearch",
   "service_hotkey": "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP",
   "manifest_url": "https://www.desearch.ai/services.json",
   "manifest_final_url": "https://www.desearch.ai/services.json",
   "description": "Live AI, web, and X search APIs for agents, search products, research tools, dashboards, and data workflows.",
   "category": "search",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.desearch.ai/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    },
    {
     "type": "mcp",
     "name": null,
     "endpoint": "https://mcp.desearch.ai/mcp",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.desearch.ai/desearch/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.desearch.ai/desearch/balance",
   "pricing_url": "https://api.desearch.ai/pricing.json",
   "docs_url": "https://www.desearch.ai/docs",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:07Z",
   "owner_flag": true
  },
  {
   "netuid": 23,
   "subnet_name": "Trishool",
   "service_name": "Trishool",
   "service_hotkey": "5HKsvivbcTKKTJEWQpsQD5Fur8CdyibHwZb8xQzrJw5rM28H",
   "manifest_url": "https://api.trishool.ai/gamma/services.json",
   "manifest_final_url": "https://api.trishool.ai/gamma/services.json",
   "description": "Confidential inference on Bittensor subnet 23, in sealed TEE boxes, over an OpenAI-compatible API.",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": "Trishool inference",
     "endpoint": "https://api.trishool.ai/gamma/openapi.json",
     "spec": null,
     "models": "https://api.trishool.ai/gamma/models",
     "pricing": "https://api.trishool.ai/gamma/models"
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.trishool.ai/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.trishool.ai/gamma/balance",
   "pricing_url": null,
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 24,
   "subnet_name": "ms.computer",
   "service_name": "ms.computer sandboxes",
   "service_hotkey": "5ELAvsvXL9kU9CMzkFcRiqFjw3QGVgA7MrvEfcHsicv5WvWX",
   "manifest_url": "https://api.ms.computer/services.json",
   "manifest_final_url": "https://api.ms.computer/services.json",
   "description": "Isolated Linux sandboxes (1 vCPU / 4 GiB / 10 GiB standard) on Bittensor SN24 miners: create, exec, files, processes. Pay per second with gamma; sign requests with your hotkey (btauth/1, receiver 5ELA",
   "category": "compute",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.ms.computer/openapi.json",
     "spec": "https://api.ms.computer/openapi.json",
     "models": null,
     "pricing": "https://api.ms.computer/v1/gamma/pricing"
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.ms.computer/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.ms.computer/v1/gamma/balance",
   "pricing_url": "https://api.ms.computer/v1/gamma/pricing",
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 25,
   "subnet_name": "UR",
   "service_name": "URnetwork",
   "service_hotkey": "5CyQFykVpfa9xgZVGgBsiNUpjbo1EihBTSkPvDC1FZbL1wxG",
   "manifest_url": "https://api.bringyour.com/pay/gamma/services.json",
   "manifest_final_url": "https://api.bringyour.com/pay/gamma/services.json",
   "description": "A decentralized VPN and proxy network. UR Pro plans and data, paid from an SN25 gamma deposit or over x402, entirely by API.",
   "category": "data",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.bringyour.com",
     "spec": "https://ur.io/openapi.yml",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": null,
     "balance": null,
     "terms": "https://api.bringyour.com/pay/gamma/terms"
    },
    {
     "type": "x402",
     "signature": null,
     "balance": null,
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": false,
   "balance_url": null,
   "pricing_url": null,
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_partial",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 26,
   "subnet_name": "Pocket",
   "service_name": "Pocket",
   "service_hotkey": "5Ckq8we9tss4YbfhkhwjMnBjMJYcVAnipaCMn3sppuGsWYtH",
   "manifest_url": "https://account.usepocket.fun/gamma/pocket.json",
   "manifest_final_url": "https://account.usepocket.fun/gamma/pocket.json",
   "description": "Pocket gives every agent its own cloud computer. Gamma spent at Pocket's service hotkey on subnet 26 becomes model credit for a Pocket account.",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://account.usepocket.fun/gamma/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://account.usepocket.fun/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://account.usepocket.fun/gamma/balance",
   "pricing_url": null,
   "docs_url": "https://usepocket.fun",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:07Z",
   "owner_flag": true
  },
  {
   "netuid": 28,
   "subnet_name": "SayGM",
   "service_name": "SayGM",
   "service_hotkey": "5Evgh9QTXJLxYLusVy3tcY5S6Z3GgRSNDb9AzXUchX5dco3P",
   "manifest_url": "https://saygm.com/services.json",
   "manifest_final_url": "https://saygm.com/gamma/services.json",
   "description": "Claude, GPT, Gemini and open models below list price. Works with your existing OpenAI, Anthropic or Gemini SDK.",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "http",
     "name": null,
     "endpoint": "https://api.saygm.com",
     "spec": "https://saygm.com/gamma/openapi.json",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.saygm.com/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.saygm.com/balance",
   "pricing_url": "https://api.saygm.com/v1/models",
   "docs_url": "https://saygm.com/gamma/guide.md",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 34,
   "subnet_name": "Yugos",
   "service_name": "Yugos",
   "service_hotkey": "5HjBSeeoz52CLfvDWDkzupqrYLHz1oToDPHjdmJjc4TF68LQ",
   "manifest_url": "https://api.yugos.ai/services.json",
   "manifest_final_url": "https://api.yugos.ai/services.json",
   "description": "Pay-per-call model inference over OpenAI- and Anthropic-compatible APIs. Gamma requests use the automatic model `yugos`, which picks a model for each request.",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.yugos.ai",
     "spec": "https://api.yugos.ai/v1/gamma/openapi.json",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.yugos.ai/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.yugos.ai/v1/gamma/balance",
   "pricing_url": "https://api.yugos.ai/v1/gamma/pricing",
   "docs_url": "https://www.yugos.ai/docs/gamma",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 36,
   "subnet_name": "Weir",
   "service_name": null,
   "service_hotkey": "5Ec48Jz5mS5kY7198cJFSDHDNPEAvDHnsCNaiB9bXq1Ux2iX",
   "manifest_url": "https://weircompute.com/gamma/weir.json",
   "manifest_final_url": "https://weircompute.com/gamma/weir.json",
   "description": null,
   "category": null,
   "manifest_version": null,
   "endpoints": [],
   "payments": [],
   "gamma": false,
   "btauth": false,
   "balance_url": null,
   "pricing_url": null,
   "docs_url": null,
   "publisher_onchain_match": null,
   "url_safety_issues": [],
   "verification": "html_not_manifest",
   "error": "manifest_url_returned_html",
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 51,
   "subnet_name": "lium.io",
   "service_name": "Lium",
   "service_hotkey": "5FTVrwEpjvpNeKwczFtYjs62GHKKLHLCdqCThtj2unZouKg1",
   "manifest_url": "https://lium.io/api/gamma/service.json",
   "manifest_final_url": "https://lium.io/api/gamma/service.json",
   "description": "GPU pods by the second. Gamma spent at Lium's service hotkey becomes the hotkey's USD balance.",
   "category": "compute",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "http",
     "name": null,
     "endpoint": "https://lium.io/api",
     "spec": "https://lium.io/api/openapi.json",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://lium.io/api/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://lium.io/api/gamma/balance",
   "pricing_url": "https://lium.io/pricing.json",
   "docs_url": "https://docs.lium.io/llms.txt",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 53,
   "subnet_name": "engy",
   "service_name": "engy",
   "service_hotkey": "5DXSBCCKH5ENuyHFNaAvtaMfbhEEWpjSJB4rzc4mJfsc1uvJ",
   "manifest_url": "https://engy.ai/services.json",
   "manifest_final_url": "https://engy.ai/services.json",
   "description": "OpenAI-compatible LLM API. Pay with gamma: spend it at engy's service hotkey and that hotkey's balance is credited at $1 per gamma plus 5%; then call the API with btauth/1-signed requests.",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "http",
     "name": null,
     "endpoint": "https://api.engy.ai",
     "spec": "https://api.engy.ai/openapi.json",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.engy.ai/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.engy.ai/gamma/balance",
   "pricing_url": "https://api.engy.ai/v1/models",
   "docs_url": "https://engy.ai/docs",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 58,
   "subnet_name": "Attune",
   "service_name": "Attune",
   "service_hotkey": "5DsnuvVczKJvrFphbzNnuRhiGhH48co7im1EzzvnWibWBp9S",
   "manifest_url": "https://api.robotensor.ai/services.json",
   "manifest_final_url": "https://api.robotensor.ai/services.json",
   "description": "Robot data (simulation and egocentric, pre-train and post-train). Robot policies. Playground runs.",
   "category": "data",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.robotensor.ai/v1",
     "spec": "https://api.robotensor.ai/openapi.json",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": null,
     "balance": "https://api.robotensor.ai/v1/gamma/wallet",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": false,
   "balance_url": "https://api.robotensor.ai/v1/gamma/wallet",
   "pricing_url": null,
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:09Z",
   "owner_flag": true
  },
  {
   "netuid": 64,
   "subnet_name": "Chutes",
   "service_name": "Chutes",
   "service_hotkey": "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV",
   "manifest_url": "https://api.chutes.ai/gamma/services.json",
   "manifest_final_url": "https://api.chutes.ai/gamma/services.json",
   "description": "Serverless AI inference on Bittensor subnet 64, with an OpenAI-compatible API.",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": "Chutes inference",
     "endpoint": "https://api.chutes.ai/gamma/openapi.json",
     "spec": null,
     "models": "https://api.chutes.ai/gamma/models",
     "pricing": "https://api.chutes.ai/gamma/models"
    },
    {
     "type": "openapi",
     "name": "Chutes platform API",
     "endpoint": "https://api.chutes.ai/openapi.json",
     "spec": null,
     "models": null,
     "pricing": "https://api.chutes.ai/pricing"
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.chutes.ai/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.chutes.ai/gamma/balance",
   "pricing_url": null,
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 67,
   "subnet_name": "Harnyx",
   "service_name": "Harnyx Research",
   "service_hotkey": "5Cm4fATsr3S1AUX9WTkwaV1qiYtzPVdRpLWSEDmvvEkoT7Rt",
   "manifest_url": "https://harnyx.ai/services.json",
   "manifest_final_url": "https://harnyx.ai/services.json",
   "description": "Deep web research with claim-level citations from Bittensor Subnet 67.",
   "category": "search",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "http",
     "name": null,
     "endpoint": "https://api.harnyx.ai",
     "spec": "https://harnyx.ai/api/gamma.openapi.json",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.harnyx.ai/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.harnyx.ai/v1/gamma/balance",
   "pricing_url": "https://harnyx.ai/pricing.json",
   "docs_url": "https://harnyx.ai/docs",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:09Z",
   "owner_flag": true
  },
  {
   "netuid": 75,
   "subnet_name": "Hippius",
   "service_name": "Hippius",
   "service_hotkey": "5G1Qj93Fy22grpiGKq6BEvqqmS2HVRs3jaEdMhq9absQzs6g",
   "manifest_url": "https://api.hippius.com/api/billing/gamma/service.json",
   "manifest_final_url": "https://api.hippius.com/api/billing/gamma/service.json",
   "description": "Hippius is a decentralized cloud (compute, confidential sandboxes, storage, S3). Gamma a hotkey spends at our service hotkey is credited, one US dollar per gamma, to that hotkey's Hippius account.",
   "category": "storage",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.hippius.com/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    },
    {
     "type": "http",
     "name": null,
     "endpoint": "https://api.hippius.com",
     "spec": "https://api.hippius.com/openapi.json",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.hippius.com/api/billing/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.hippius.com/api/billing/gamma/balance",
   "pricing_url": "https://api.hippius.com/api/billing/gamma/pricing",
   "docs_url": "https://docs.hippius.com/llms.txt",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:08Z",
   "owner_flag": true
  },
  {
   "netuid": 76,
   "subnet_name": "Ormas",
   "service_name": "Ormas",
   "service_hotkey": "5CqaQ34dznCVTdrpcxoiTKcSTbZ87x3oSjJh5G1rTERmcCWK",
   "manifest_url": "https://api.ormas.ai/services.json",
   "manifest_final_url": "https://api.ormas.ai/services.json",
   "description": "Coding tasks priced per accepted outcome, on Bittensor subnet 76. Miners bid on whole tasks and are paid only when the delivery is accepted. Gamma terms: https://ormas.ai/docs/sn76-gamma",
   "category": "other",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.ormas.ai",
     "spec": "https://api.ormas.ai/v1/public/openapi.json",
     "models": null,
     "pricing": null
    },
    {
     "type": "docs",
     "name": null,
     "endpoint": "https://ormas.ai/docs",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.ormas.ai/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.ormas.ai/v1/gamma/balance",
   "pricing_url": "https://api.ormas.ai/v1/public/pricing.json",
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:09Z",
   "owner_flag": true
  },
  {
   "netuid": 80,
   "subnet_name": "OpenRoboto",
   "service_name": null,
   "service_hotkey": "5HTwtytUfeUhK4p8NRCGppjUZrhJ5ckoRHeVWEQafg2N1Zo6",
   "manifest_url": "https://www.openroboto.ai/",
   "manifest_final_url": "https://www.openroboto.ai/",
   "description": null,
   "category": null,
   "manifest_version": null,
   "endpoints": [],
   "payments": [],
   "gamma": false,
   "btauth": false,
   "balance_url": null,
   "pricing_url": null,
   "docs_url": null,
   "publisher_onchain_match": null,
   "url_safety_issues": [],
   "verification": "html_not_manifest",
   "error": "manifest_url_returned_html",
   "last_checked": "2026-12-22T10:12:09Z",
   "owner_flag": true
  },
  {
   "netuid": 81,
   "subnet_name": "Reliquary",
   "service_name": "Reliquary",
   "service_hotkey": "5H47sFL6bGi3xPLzKpHxFqjBnmRZkQh4gk5jzkCeNXn4wdDa",
   "manifest_url": "https://api.reliqua.ai/api/gamma/services.json",
   "manifest_final_url": "https://api.reliqua.ai/api/gamma/services.json",
   "description": "Verified checkpoint evaluations on qualified sets through the native API. Pay with SN81 gamma and sign requests with the paying hotkey (btauth/1).",
   "category": "other",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.reliqua.ai/api/v1/evaluations",
     "spec": "https://api.reliqua.ai/api/gamma/evaluations.openapi.json",
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.reliqua.ai/api/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.reliqua.ai/api/gamma/balance",
   "pricing_url": "https://api.reliqua.ai/api/gamma/pricing",
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:09Z",
   "owner_flag": true
  },
  {
   "netuid": 85,
   "subnet_name": "Vidaio",
   "service_name": "VIDAIO",
   "service_hotkey": "5FR392L6eKrTGwUjQurpxw89YUe7LzKANktDwRKLYYSgwxhb",
   "manifest_url": "https://api.vidaio.io/services.json",
   "manifest_final_url": "https://api.vidaio.io/services.json",
   "description": "Video compression, upscaling, transcription and translation by API. Jobs are priced per minute of source video and run asynchronously: start one, poll its status, fetch its result. A job that fails is",
   "category": "media",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.vidaio.io/gamma/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.vidaio.io/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.vidaio.io/gamma/balance",
   "pricing_url": "https://api.vidaio.io/pricing",
   "docs_url": "https://platform.vidaio.io/articles/build-with-the-api",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:09Z",
   "owner_flag": true
  },
  {
   "netuid": 90,
   "subnet_name": "KubeTEE",
   "service_name": "KubeTEE",
   "service_hotkey": "5EKtGWqskt8qBqdAZ78pSWRCYRuYmDc5XbwJPDqH1EpiSTEE",
   "manifest_url": "https://llm.kubetee.ai/gamma/services.json",
   "manifest_final_url": "https://llm.kubetee.ai/gamma/services.json",
   "description": "Confidential AI inference in trusted execution environments: OpenAI- and Anthropic-compatible APIs for chat and embeddings, decision models, image and video generation, and an MCP gateway, paid with g",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://llm.kubetee.ai/gamma/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    },
    {
     "type": "mcp",
     "name": null,
     "endpoint": "https://llm.kubetee.ai/mcp/",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://llm.kubetee.ai/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://llm.kubetee.ai/gamma/balance",
   "pricing_url": "https://llm.kubetee.ai/gamma/pricing.json",
   "docs_url": "https://kubetee.ai",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:09Z",
   "owner_flag": true
  },
  {
   "netuid": 91,
   "subnet_name": "cascade",
   "service_name": "Ephemeris",
   "service_hotkey": "5FcCsoB2R5M55RdrNrvPQv7xmLJRFzs7R7C73UUSxgUCyfsw",
   "manifest_url": "https://api.cascade.industries/services.json",
   "manifest_final_url": "https://api.cascade.industries/services.json",
   "description": "Probabilistic time-series forecasting API: send numeric history, get quantile forecasts from a panel of zero-shot foundation models plus Cascade Market v1.0 (cascade-market-v1), a market model fine-tu",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.cascade.industries/openapi-m1.json",
     "spec": null,
     "models": null,
     "pricing": null
    },
    {
     "type": "mcp",
     "name": null,
     "endpoint": "https://api.cascade.industries/api/mcp",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.cascade.industries/api/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.cascade.industries/api/v1/gamma/balance",
   "pricing_url": "https://api.cascade.industries/api/v1/pricing",
   "docs_url": "https://ephemeris.cascade.industries/docs",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:10Z",
   "owner_flag": true
  },
  {
   "netuid": 94,
   "subnet_name": "Cathedral",
   "service_name": "Cathedral",
   "service_hotkey": "5FQsFkui1UvS7S7Sf3JAqN9FPCR7RmufSEZTGuVPPN5EDmsN",
   "manifest_url": "https://cathedral.computer/v1/gamma/services.json",
   "manifest_final_url": "https://cathedral.computer/v1/gamma/services.json",
   "description": "Confidential sandboxes (AMD SEV-SNP) on Bittensor SN94, billed per second in US dollars. Gamma spent at a Cathedral service hotkey becomes that hotkey's balance; paid routes take btauth/1 signed by th",
   "category": "other",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.polaris.computer/v1/gamma/openapi.json",
     "spec": null,
     "models": null,
     "pricing": "https://api.polaris.computer/v1/gamma/pricing"
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://cathedral.computer/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://cathedral.computer/v1/gamma/balance",
   "pricing_url": "https://api.polaris.computer/v1/gamma/pricing",
   "docs_url": "https://cathedral.computer/docs/",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:10Z",
   "owner_flag": true
  },
  {
   "netuid": 103,
   "subnet_name": "Terza Inference",
   "service_name": null,
   "service_hotkey": "5FCSL8R69CXweUjewpoGUpDnYFcFg3Q1J4tQbNHj23SbLgUc",
   "manifest_url": "https://terza.si",
   "manifest_final_url": "https://terza.si",
   "description": null,
   "category": null,
   "manifest_version": null,
   "endpoints": [],
   "payments": [],
   "gamma": false,
   "btauth": false,
   "balance_url": null,
   "pricing_url": null,
   "docs_url": null,
   "publisher_onchain_match": null,
   "url_safety_issues": [],
   "verification": "html_not_manifest",
   "error": "manifest_url_returned_html",
   "last_checked": "2026-12-22T10:12:09Z",
   "owner_flag": true
  },
  {
   "netuid": 105,
   "subnet_name": "Beam",
   "service_name": "Beam",
   "service_hotkey": "5HBSExJPHsaHV3TuohhRi4oajphhVXFyanhWN96Ed3DHHTY4",
   "manifest_url": "https://api.b1m.ai/services.json",
   "manifest_final_url": "https://api.b1m.ai/services.json",
   "description": "Decentralized data transfer on Bittensor subnet 105: transfers between object stores, Rooms and the telemetry API, paid per use in US dollars.",
   "category": "storage",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://api.b1m.ai/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.b1m.ai/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.b1m.ai/v1/gamma/balance",
   "pricing_url": "https://api.b1m.ai/v1/pricing",
   "docs_url": "https://docs.b1m.ai/docs/billing#pay-with-gamma",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:10Z",
   "owner_flag": true
  },
  {
   "netuid": 110,
   "subnet_name": "Green Compute",
   "service_name": null,
   "service_hotkey": "5CCf21ieTFDMkVMs9BHe2Tb6ysVDGVHqbgKjU21CURLPq32d",
   "manifest_url": "https://api.green-compute.com/gamma/services.json",
   "manifest_final_url": null,
   "description": null,
   "category": null,
   "manifest_version": null,
   "endpoints": [],
   "payments": [],
   "gamma": false,
   "btauth": false,
   "balance_url": null,
   "pricing_url": null,
   "docs_url": null,
   "publisher_onchain_match": null,
   "url_safety_issues": [],
   "verification": "unreachable",
   "error": "ConnectError: [Errno 101] Network is unreachable",
   "last_checked": "2026-12-22T10:12:19Z",
   "owner_flag": false
  },
  {
   "netuid": 116,
   "subnet_name": "Carbon",
   "service_name": "Carbon Subnet 116 \u2014 Blind JAX Physics Evaluation",
   "service_hotkey": "5DDLUnX2yicKLC1T5PN7bkwgU51buJt93XQFV1giqhDsGUTk",
   "manifest_url": "https://dashboard.carbonphysics.ai/services.json",
   "manifest_final_url": "https://dashboard.carbonphysics.ai/services.json",
   "description": "Blind 3D PDE reference-solver evaluation across 12 live Bittensor SN116 engineering challenges. Dual-rail miner submission fees: 2.25 gamma ($2.25 USD) via spend-gamma or 0.0125 TAO via stake-burn.",
   "category": "other",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://dashboard.carbonphysics.ai/services/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://dashboard.carbonphysics.ai/api/gamma-balance.json",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://dashboard.carbonphysics.ai/api/gamma-balance.json",
   "pricing_url": "https://dashboard.carbonphysics.ai/services/pricing.json",
   "docs_url": "https://github.com/carbonphysicsai/Carbon/blob/main/kits/README.md",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:10Z",
   "owner_flag": true
  },
  {
   "netuid": 117,
   "subnet_name": "everyframe.studio",
   "service_name": "EveryFrame",
   "service_hotkey": "5G9K4zDrdcAE8F1MaaZNxLGXuhMApR5ENZGTs2wAEhiptHEf",
   "manifest_url": "https://app.everyframe.studio/services.json",
   "manifest_final_url": "https://app.everyframe.studio/services.json",
   "description": "AI video, image and speech generation for agents. Spend SN117 Gamma at the publisher hotkey, then sign every API request with your hotkey (btauth/1). No sign-up or API key. 1 Gamma = 1 USD.",
   "category": "media",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://app.everyframe.studio/api/v1/openapi.json",
     "spec": null,
     "models": null,
     "pricing": "https://app.everyframe.studio/api/v1/render/models, https://app.everyframe.studio/api/v1/speech/models"
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://app.everyframe.studio/api/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://app.everyframe.studio/api/v1/gamma/balance",
   "pricing_url": "https://app.everyframe.studio/api/v1/render/models, https://app.everyframe.studio/api/v1/speech/models",
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:10Z",
   "owner_flag": true
  },
  {
   "netuid": 118,
   "subnet_name": "HeyDitto",
   "service_name": "Ditto",
   "service_hotkey": "5HEouuDaDASnWdqDwYtwQATS5z916W9DyDAtK6WyB2jPRReb",
   "manifest_url": "https://api.heyditto.ai/api/v5/chain-gamma/public/services.json",
   "manifest_final_url": "https://api.heyditto.ai/api/v5/chain-gamma/public/services.json",
   "description": "Ditto Router: OpenAI- and Anthropic-compatible LLM inference with memory. Spend gamma at a publisher hotkey with spend_gamma; your hotkey becomes a Ditto account credited in USD (1 gamma = 1 USD), and",
   "category": "inference",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://router.heyditto.ai/v1/gamma/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://api.heyditto.ai/api/v5/chain-gamma/public/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://api.heyditto.ai/api/v5/chain-gamma/public/balance",
   "pricing_url": "https://router.heyditto.ai/v1/gamma/pricing.json",
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:10Z",
   "owner_flag": true
  },
  {
   "netuid": 127,
   "subnet_name": "Zils",
   "service_name": "Zils",
   "service_hotkey": "5EKrpcqVNWfVfmKiq8v3LRrgb3E3ENBwYzmAziDhMK58gtb5",
   "manifest_url": "https://training.zils.ai/decision/v1/gamma/services.json",
   "manifest_final_url": "https://training.zils.ai/decision/v1/gamma/services.json",
   "description": "Typed decision models: ask yes/no, choice and score questions about any JSON state and get calibrated probabilities. Train a custom model on your own labeled examples. Pay with gamma; your hotkey is t",
   "category": "inference",
   "manifest_version": null,
   "endpoints": [
    {
     "type": "openapi",
     "name": "Decision API",
     "endpoint": "https://training.zils.ai/decision/v1/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    },
    {
     "type": "openapi",
     "name": "Training API",
     "endpoint": "https://training.zils.ai/decision/v1/gamma/training-openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://training.zils.ai/decision/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://training.zils.ai/decision/v1/gamma/balance",
   "pricing_url": "https://training.zils.ai/decision/v1/gamma/pricing",
   "docs_url": "https://docs.zils.ai",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:10Z",
   "owner_flag": true
  },
  {
   "netuid": 130,
   "subnet_name": "Atlas",
   "service_name": "Atlasbox",
   "service_hotkey": "5GvNpzMt4J2MLbNveocrwvj3KLM6zNf6R2DxAVwXhMkjqjE1",
   "manifest_url": "https://atlasbox.cloud/api/v1/gamma/services.json",
   "manifest_final_url": "https://atlasbox.cloud/api/v1/gamma/services.json",
   "description": "Linux servers with dedicated vCPUs and NVMe disk on physical machines: Ubuntu 24.04 LTS, root over SSH. Order a server with one signed call and pay with gamma.",
   "category": "compute",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "openapi",
     "name": null,
     "endpoint": "https://atlasbox.cloud/api/v1/gamma/openapi.json",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": "btauth/1",
     "balance": "https://atlasbox.cloud/api/v1/gamma/balance",
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": true,
   "balance_url": "https://atlasbox.cloud/api/v1/gamma/balance",
   "pricing_url": "https://atlasbox.cloud/api/v1/gamma/plans",
   "docs_url": "https://atlasbox.cloud/plans",
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:10Z",
   "owner_flag": true
  },
  {
   "netuid": 134,
   "subnet_name": "Chain Insights",
   "service_name": "Chain Insights Graph",
   "service_hotkey": "5GzwfES3peBuoZ9tdSj21vaemYBgCFwzVdKhKpih7itZGhB6",
   "manifest_url": "https://mcp.chain-insights.ai/services.json",
   "manifest_final_url": "https://mcp.chain-insights.ai/services.json",
   "description": "Prepaid query credit, paid with Subnet 134 Gamma. Buy it with \"cia credits buy\". Other ways to pay cannot sign in. Spending Gamma is final. You can use this credit for Chain Insights queries only. You",
   "category": "other",
   "manifest_version": 1,
   "endpoints": [
    {
     "type": "mcp",
     "name": null,
     "endpoint": "https://mcp.chain-insights.ai/mcp",
     "spec": null,
     "models": null,
     "pricing": null
    }
   ],
   "payments": [
    {
     "type": "gamma",
     "signature": null,
     "balance": "https://mcp.chain-insights.ai/gamma/balance",
     "terms": null
    },
    {
     "type": "x402",
     "signature": null,
     "balance": null,
     "terms": null
    }
   ],
   "gamma": true,
   "btauth": false,
   "balance_url": "https://mcp.chain-insights.ai/gamma/balance",
   "pricing_url": "https://mcp.chain-insights.ai/pricing.json",
   "docs_url": null,
   "publisher_onchain_match": true,
   "url_safety_issues": [],
   "verification": "manifest_ok",
   "error": null,
   "last_checked": "2026-12-22T10:12:11Z",
   "owner_flag": true
  }
 ],
 "ledger": {
  "requests": [
   {
    "id": "2cb47ef0-9be3-497d-9d2a-adf02ca3c851",
    "ts_utc": "2026-12-22T10:18:56Z",
    "service": "Chutes",
    "netuid": 64,
    "service_hotkey": "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "models",
    "http_status": 200,
    "latency_ms": 627,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "http_observation",
    "notes": null
   },
   {
    "id": "b9fe53d3-4831-434e-9bb0-0dbaaa9a2438",
    "ts_utc": "2026-12-22T10:12:24Z",
    "service": "Chutes",
    "netuid": 64,
    "service_hotkey": "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 720,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "0deaa1c4-4352-4f84-9259-44f829b73d75",
    "ts_utc": "2026-12-22T10:12:22Z",
    "service": "Desearch",
    "netuid": 22,
    "service_hotkey": "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 917,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "2375fdda-cd88-464a-9935-bafa140d82d2",
    "ts_utc": "2026-12-22T01:52:44Z",
    "service": "Desearch",
    "netuid": 22,
    "service_hotkey": "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 358,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "8c9498b6-2ca3-4771-9fa2-b2df1a5c7b37",
    "ts_utc": "2026-12-22T01:31:46Z",
    "service": "Desearch",
    "netuid": 22,
    "service_hotkey": "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 501,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "6ebf7f30-22fc-4dbd-8caa-a696272f267d",
    "ts_utc": "2026-12-22T01:29:56Z",
    "service": "Desearch",
    "netuid": 22,
    "service_hotkey": "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 548,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "a802ec05-4fbe-40dd-a26b-7aeaa3252a0d",
    "ts_utc": "2026-12-22T00:46:44Z",
    "service": "SayGM",
    "netuid": 28,
    "service_hotkey": "5Evgh9QTXJLxYLusVy3tcY5S6Z3GgRSNDb9AzXUchX5dco3P",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "models",
    "http_status": 200,
    "latency_ms": 1323,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "http_observation",
    "notes": null
   },
   {
    "id": "0016a8a1-7cd1-4b26-ba3b-80c0d714df57",
    "ts_utc": "2026-12-22T00:46:41Z",
    "service": "Chutes",
    "netuid": 64,
    "service_hotkey": "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "models",
    "http_status": 200,
    "latency_ms": 507,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "http_observation",
    "notes": null
   },
   {
    "id": "8da6e739-c862-4022-886c-be055e4a2562",
    "ts_utc": "2026-12-22T00:46:38Z",
    "service": "Targon",
    "netuid": 4,
    "service_hotkey": "5ERJLYPFSqWb7pv2NF64AnGjz5dL6DmJrsQ9WjiWy7ANrsJ8",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 998,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "71ce8c95-41c6-4b9c-ad50-cea6d4209250",
    "ts_utc": "2026-12-22T00:46:33Z",
    "service": "Hippius",
    "netuid": 75,
    "service_hotkey": "5G1Qj93Fy22grpiGKq6BEvqqmS2HVRs3jaEdMhq9absQzs6g",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 2551,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "1184ada4-9bc7-4b72-8345-213eaf6f2407",
    "ts_utc": "2026-12-22T00:46:22Z",
    "service": "engy",
    "netuid": 53,
    "service_hotkey": "5DXSBCCKH5ENuyHFNaAvtaMfbhEEWpjSJB4rzc4mJfsc1uvJ",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 1084,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "628008b5-f7af-4633-866f-72d8a0c0cb44",
    "ts_utc": "2026-12-22T00:46:16Z",
    "service": "SayGM",
    "netuid": 28,
    "service_hotkey": "5Evgh9QTXJLxYLusVy3tcY5S6Z3GgRSNDb9AzXUchX5dco3P",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 1538,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "29e85166-f332-4a65-8a51-461ff04543e8",
    "ts_utc": "2026-12-22T00:46:09Z",
    "service": "Chutes",
    "netuid": 64,
    "service_hotkey": "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 641,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   },
   {
    "id": "a64607da-c7dd-4947-8bc8-70210a168813",
    "ts_utc": "2026-12-22T00:46:06Z",
    "service": "Desearch",
    "netuid": 22,
    "service_hotkey": "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP",
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "operation": "balance",
    "http_status": 200,
    "latency_ms": 1161,
    "cost_usd_reported": null,
    "cost_source": "none_readonly",
    "payment_status": "not_charged",
    "verification": "signed_hotkey_echo",
    "notes": null
   }
  ],
  "spends": [],
  "snapshots": [
   {
    "id": 1,
    "ts_utc": "2026-12-22T00:46:06Z",
    "service": "Desearch",
    "netuid": 22,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.00",
    "used_usd": "0.00",
    "remaining_usd": "0.00",
    "raw_json": "{\"credited_usd\": \"0.00\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.00\", \"used_usd\": \"0.00\"}"
   },
   {
    "id": 2,
    "ts_utc": "2026-12-22T00:46:09Z",
    "service": "Chutes",
    "netuid": 64,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.000000",
    "used_usd": "0.000000",
    "remaining_usd": "0.000000",
    "raw_json": "{\"credited_usd\": \"0.000000\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.000000\", \"used_usd\": \"0.000000\"}"
   },
   {
    "id": 3,
    "ts_utc": "2026-12-22T00:46:16Z",
    "service": "SayGM",
    "netuid": 28,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.00",
    "used_usd": "0.00",
    "remaining_usd": "0.00",
    "raw_json": "{\"credited_usd\": \"0.00\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.00\", \"used_usd\": \"0.00\"}"
   },
   {
    "id": 4,
    "ts_utc": "2026-12-22T00:46:22Z",
    "service": "engy",
    "netuid": 53,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.00",
    "used_usd": "0.00",
    "remaining_usd": "0.00",
    "raw_json": "{\"credited_usd\": \"0.00\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.00\", \"used_usd\": \"0.00\"}"
   },
   {
    "id": 5,
    "ts_utc": "2026-12-22T00:46:33Z",
    "service": "Hippius",
    "netuid": 75,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.000000000",
    "used_usd": "0.000000000",
    "remaining_usd": "0.000000000",
    "raw_json": "{\"credited_usd\": \"0.000000000\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.000000000\", \"used_usd\": \"0.000000000\"}"
   },
   {
    "id": 6,
    "ts_utc": "2026-12-22T00:46:38Z",
    "service": "Targon",
    "netuid": 4,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.00",
    "used_usd": "0.00",
    "remaining_usd": "0.00",
    "raw_json": "{\"credited_usd\": \"0.00\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.00\", \"used_usd\": \"0.00\"}"
   },
   {
    "id": 7,
    "ts_utc": "2026-12-22T01:29:56Z",
    "service": "Desearch",
    "netuid": 22,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.00",
    "used_usd": "0.00",
    "remaining_usd": "0.00",
    "raw_json": "{\"credited_usd\": \"0.00\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.00\", \"used_usd\": \"0.00\"}"
   },
   {
    "id": 8,
    "ts_utc": "2026-12-22T01:31:46Z",
    "service": "Desearch",
    "netuid": 22,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.00",
    "used_usd": "0.00",
    "remaining_usd": "0.00",
    "raw_json": "{\"credited_usd\": \"0.00\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.00\", \"used_usd\": \"0.00\"}"
   },
   {
    "id": 9,
    "ts_utc": "2026-12-22T01:52:44Z",
    "service": "Desearch",
    "netuid": 22,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.00",
    "used_usd": "0.00",
    "remaining_usd": "0.00",
    "raw_json": "{\"credited_usd\": \"0.00\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.00\", \"used_usd\": \"0.00\"}"
   },
   {
    "id": 10,
    "ts_utc": "2026-12-22T10:12:22Z",
    "service": "Desearch",
    "netuid": 22,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.00",
    "used_usd": "0.00",
    "remaining_usd": "0.00",
    "raw_json": "{\"credited_usd\": \"0.00\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.00\", \"used_usd\": \"0.00\"}"
   },
   {
    "id": 11,
    "ts_utc": "2026-12-22T10:12:24Z",
    "service": "Chutes",
    "netuid": 64,
    "user_hotkey": "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
    "credited_usd": "0.000000",
    "used_usd": "0.000000",
    "remaining_usd": "0.000000",
    "raw_json": "{\"credited_usd\": \"0.000000\", \"hotkey\": \"5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s\", \"remaining_usd\": \"0.000000\", \"used_usd\": \"0.000000\"}"
   }
  ]
 },
 "disclaimers": [
  "Cached service catalog data is NOT live chain state; see snapshot.scanned_at.",
  "Requests are LOCAL receipts; cost_usd_reported is service-reported when present.",
  "chain_spends are FUNDING events (not per-request). gamma_spent on chain is an aggregate counter.",
  "The browser console is read-only: it holds no keys and cannot sign or pay."
 ]
};
