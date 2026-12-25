(window.RECORDED ??= {}).prompt = {
 "model": "qwen3:4b-instruct",
 "ha": "2026.12.3",
 "question": "Is the front door locked?",
 "recorded": "2026-12-24",
 "tree": {
  "L": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2228,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1600,
     "tokens_in": 2390,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1600,
     "end": 1601,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1601,
     "end": 2228,
     "tokens_in": 2477,
     "tokens_out": 9
    }
   ]
  },
  "U": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2933,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 2458,
     "tokens_in": 2390,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 2458,
     "end": 2458,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 2458,
     "end": 2933,
     "tokens_in": 2477,
     "tokens_out": 9
    }
   ]
  },
  "LL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2980,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1658,
     "tokens_in": 2501,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1658,
     "end": 1659,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1659,
     "end": 2979,
     "tokens_in": 2588,
     "tokens_out": 9
    }
   ]
  },
  "UL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2225,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1728,
     "tokens_in": 2501,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1728,
     "end": 1729,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1729,
     "end": 2225,
     "tokens_in": 2588,
     "tokens_out": 9
    }
   ]
  },
  "LU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 571,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 570,
     "tokens_in": 2501,
     "tokens_out": 9
    }
   ]
  },
  "UU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2090,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1545,
     "tokens_in": 2501,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1545,
     "end": 1546,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1546,
     "end": 2089,
     "tokens_in": 2588,
     "tokens_out": 9
    }
   ]
  },
  "LLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2034,
   "steps": [
    {
     "step": "chat",
     "start": 5,
     "end": 1539,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1539,
     "end": 1540,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1540,
     "end": 2034,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "ULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 3516,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 2989,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 2989,
     "end": 2990,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 2990,
     "end": 3516,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "LUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 520,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 519,
     "tokens_in": 2525,
     "tokens_out": 9
    }
   ]
  },
  "UUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2324,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1829,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1830,
     "end": 1830,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1830,
     "end": 2320,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "LLU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 3184,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 2267,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 2268,
     "end": 2268,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 2268,
     "end": 3184,
     "tokens_in": 2699,
     "tokens_out": 14
    }
   ]
  },
  "ULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2483,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1942,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1943,
     "end": 1943,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1943,
     "end": 2482,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "LUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 549,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 549,
     "tokens_in": 2525,
     "tokens_out": 9
    }
   ]
  },
  "UUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2062,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1595,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1595,
     "end": 1596,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1596,
     "end": 2062,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "LLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2245,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 1729,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1729,
     "end": 1729,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1729,
     "end": 2245,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "ULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2415,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1892,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1892,
     "end": 1892,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1892,
     "end": 2415,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 560,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 560,
     "tokens_in": 2549,
     "tokens_out": 9
    }
   ]
  },
  "UULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2041,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1552,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1552,
     "end": 1552,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1552,
     "end": 2040,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2190,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1674,
     "tokens_in": 2728,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1674,
     "end": 1675,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1675,
     "end": 2190,
     "tokens_in": 2815,
     "tokens_out": 9
    }
   ]
  },
  "ULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2472,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1888,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1889,
     "end": 1889,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1889,
     "end": 2471,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 605,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 604,
     "tokens_in": 2549,
     "tokens_out": 9
    }
   ]
  },
  "UUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2226,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1701,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1702,
     "end": 1702,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1702,
     "end": 2226,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LLLU": {
   "answer": "No, the front door is not locked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2471,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 1839,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1839,
     "end": 1840,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1840,
     "end": 2471,
     "tokens_in": 2810,
     "tokens_out": 10
    }
   ]
  },
  "ULLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2095,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1633,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1634,
     "end": 1634,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1634,
     "end": 2095,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 476,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 476,
     "tokens_in": 2549,
     "tokens_out": 9
    }
   ]
  },
  "UULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2222,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1698,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1699,
     "end": 1699,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1699,
     "end": 2221,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LLUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2330,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1612,
     "tokens_in": 2728,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1613,
     "end": 1613,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1613,
     "end": 2329,
     "tokens_in": 2815,
     "tokens_out": 14
    }
   ]
  },
  "ULUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2327,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1851,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1851,
     "end": 1852,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1852,
     "end": 2326,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LUUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 604,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 603,
     "tokens_in": 2549,
     "tokens_out": 9
    }
   ]
  },
  "UUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2358,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1762,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1763,
     "end": 1763,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1763,
     "end": 2358,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LLLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2329,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1777,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1777,
     "end": 1777,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1778,
     "end": 2328,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "ULLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2239,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1732,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1732,
     "end": 1732,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1732,
     "end": 2238,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 518,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 518,
     "tokens_in": 2573,
     "tokens_out": 9
    }
   ]
  },
  "UULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2322,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1833,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1833,
     "end": 1833,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1834,
     "end": 2321,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LLULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2187,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1694,
     "tokens_in": 2839,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1694,
     "end": 1695,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1695,
     "end": 2187,
     "tokens_in": 2926,
     "tokens_out": 9
    }
   ]
  },
  "ULULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2274,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1753,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1753,
     "end": 1753,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1753,
     "end": 2273,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LUULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 518,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 518,
     "tokens_in": 2573,
     "tokens_out": 9
    }
   ]
  },
  "UUULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 735,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 734,
     "tokens_in": 2834,
     "tokens_out": 9
    }
   ]
  },
  "LLLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2590,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 2080,
     "tokens_in": 2835,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 2080,
     "end": 2081,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 2081,
     "end": 2590,
     "tokens_in": 2922,
     "tokens_out": 9
    }
   ]
  },
  "ULLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2228,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1780,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1780,
     "end": 1780,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1780,
     "end": 2228,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 486,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 486,
     "tokens_in": 2573,
     "tokens_out": 9
    }
   ]
  },
  "UULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2459,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1898,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1898,
     "end": 1899,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1899,
     "end": 2459,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LLUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2311,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1785,
     "tokens_in": 2844,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1785,
     "end": 1785,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1785,
     "end": 2311,
     "tokens_in": 2931,
     "tokens_out": 9
    }
   ]
  },
  "ULUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2367,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1789,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1789,
     "end": 1789,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1789,
     "end": 2367,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LUUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 507,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 507,
     "tokens_in": 2573,
     "tokens_out": 9
    }
   ]
  },
  "UUUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2524,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1940,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1940,
     "end": 1941,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1941,
     "end": 2524,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LLLLU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2762,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 1943,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1943,
     "end": 1944,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1944,
     "end": 2761,
     "tokens_in": 2921,
     "tokens_out": 14
    }
   ]
  },
  "ULLLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2178,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1678,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1678,
     "end": 1679,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1679,
     "end": 2177,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LULLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 855,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 854,
     "tokens_in": 2573,
     "tokens_out": 9
    }
   ]
  },
  "UULLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2321,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1799,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1799,
     "end": 1799,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1799,
     "end": 2321,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LLULU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2467,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1751,
     "tokens_in": 2839,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1754,
     "end": 1755,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1755,
     "end": 2466,
     "tokens_in": 2926,
     "tokens_out": 14
    }
   ]
  },
  "ULULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2237,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1633,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1634,
     "end": 1634,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1634,
     "end": 2237,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LUULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 523,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 522,
     "tokens_in": 2573,
     "tokens_out": 9
    }
   ]
  },
  "UUULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 716,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 716,
     "tokens_in": 2834,
     "tokens_out": 9
    }
   ]
  },
  "LLLUU": {
   "answer": "No, the front door is not locked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2303,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1749,
     "tokens_in": 2835,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1749,
     "end": 1749,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1749,
     "end": 2302,
     "tokens_in": 2922,
     "tokens_out": 10
    }
   ]
  },
  "ULLUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2311,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1807,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1807,
     "end": 1808,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1808,
     "end": 2310,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LULUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 545,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 544,
     "tokens_in": 2573,
     "tokens_out": 9
    }
   ]
  },
  "UULUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2314,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1822,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1822,
     "end": 1823,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1823,
     "end": 2313,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LLUUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2437,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1687,
     "tokens_in": 2844,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1687,
     "end": 1687,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1687,
     "end": 2436,
     "tokens_in": 2931,
     "tokens_out": 14
    }
   ]
  },
  "ULUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2353,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1841,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1841,
     "end": 1841,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1841,
     "end": 2353,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LUUUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 550,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 549,
     "tokens_in": 2573,
     "tokens_out": 9
    }
   ]
  },
  "UUUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2392,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1824,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1824,
     "end": 1825,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1825,
     "end": 2392,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  }
 }
};
