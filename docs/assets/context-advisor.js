/* ============================================================================
 * Lean Indian Law -- Interactive "Is It Legal?" Context-Gathering Advisor
 * (docs/assets/context-advisor.js)
 *
 * Zero-dependency UMD module: exposes window.IndianLawAdvisor (browser)
 * and module.exports (Node.js).
 *
 * Guarantees:
 *   1. Pure ASCII, zero emojis, zero arrows, zero network calls.
 *   2. 26 everyday Indian citizen legal scenarios with 2-3 one-tap context
 *      follow-up questions that dynamically tailor the verdict.
 *   3. Universal Context Advisor fallback for any question outside the 26
 *      scenarios, grounded in retrieved verified Indian rules/statutes.
 * ============================================================================ */
(function (root, factory) {
  "use strict";
  var api = factory();
  if (typeof module === "object" && module && module.exports) {
    module.exports = api;
  }
  if (typeof window !== "undefined") {
    window.IndianLawAdvisor = api;
  } else if (root && typeof root === "object") {
    root.IndianLawAdvisor = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  var VERDICT_LABELS = Object.freeze({
    illegal: "NO - THIS IS ILLEGAL",
    legal: "YES - LEGALLY ALLOWED",
    conditional: "IT DEPENDS - CHECK CONDITIONS"
  });

  var HELPLINES = Object.freeze({
    police: Object.freeze({ label: "Police Emergency", number: "112" }),
    cyber: Object.freeze({ label: "National Cybercrime Helpline", number: "1930" }),
    antiCorruption: Object.freeze({ label: "Anti-Corruption Helpline", number: "1064" }),
    women: Object.freeze({ label: "Women Helpline", number: "181" }),
    womenPolice: Object.freeze({ label: "Women in Distress", number: "1091" }),
    consumer: Object.freeze({ label: "National Consumer Helpline", number: "1915" }),
    rbi: Object.freeze({ label: "RBI Ombudsman (CMS)", number: "14448" }),
    passport: Object.freeze({ label: "Passport Seva Helpline", number: "1800-11-1556" }),
    nalsa: Object.freeze({ label: "NALSA Free Legal Aid", number: "15100" }),
    ambulance: Object.freeze({ label: "Medical Emergency", number: "108" }),
    epfo: Object.freeze({ label: "Labour / EPFO Helpline", number: "14434" }),
    nhrc: Object.freeze({ label: "NHRC Human Rights", number: "14433" })
  });

  var HERO_EXAMPLES = Object.freeze([
    "Police checking my phone",
    "Traffic cop took bike keys",
    "Landlord keeping deposit",
    "Can I fight back in self-defence?",
    "Employer not paying salary",
    "Cheque bounced - what now?"
  ]);

  function cleanText(str) {
    return String(str == null ? "" : str)
      .replace(/\s+/g, " ")
      .trim();
  }

  function stripInternalIds(str) {
    return cleanText(
      String(str == null ? "" : str)
        .replace(/\(?\s*Lean ref:[^)]*\)?/gi, "")
        .replace(/\bIndianLaw\.[A-Za-z0-9_.\-]+/g, "")
        .replace(/\bIND_[a-z0-9_]+/gi, "")
    );
  }

  function normalizeQuery(str) {
    return String(str == null ? "" : str)
      .toLowerCase()
      .replace(/[^a-z0-9\s]/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function hasWord(haystack, word) {
    if (!haystack || !word) return false;
    var escaped = word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return new RegExp("(?:^|\\s)" + escaped + "(?:$|\\s)").test(haystack);
  }

  function pickHelplines(keys) {
    var out = [];
    for (var i = 0; i < keys.length; i++) {
      var h = HELPLINES[keys[i]];
      if (h) out.push({ label: h.label, number: h.number });
    }
    return out;
  }

  function makeVerdict(verdictType, fields) {
    var vType =
      verdictType === "illegal" || verdictType === "legal" || verdictType === "conditional"
        ? verdictType
        : "conditional";
    var f = fields || {};
    return {
      verdictType: vType,
      verdictLabel: VERDICT_LABELS[vType],
      headline: cleanText(f.headline || ""),
      explanation: cleanText(f.explanation || ""),
      keyLaw: stripInternalIds(f.keyLaw || ""),
      whatToSay: cleanText(f.whatToSay || ""),
      actionSteps: Array.isArray(f.actionSteps) ? f.actionSteps.map(cleanText).filter(Boolean) : [],
      doNot: cleanText(f.doNot || ""),
      rtiSuggested: Boolean(f.rtiSuggested),
      bribeSuggested: Boolean(f.bribeSuggested),
      helplines: Array.isArray(f.helplines) ? f.helplines : []
    };
  }

  var SCENARIOS = [
    /* 1. Police Checking Your Phone */
    {
      id: "phone_search",
      title: "Police Checking Your Phone",
      triggers: [
        "check my phone", "checking my phone", "check phone", "checking phone",
        "unlock phone", "unlock my phone", "phone unlock", "whatsapp",
        "scroll phone", "read my chats", "phone passcode", "phone search",
        "seize phone", "police phone", "cop phone"
      ],
      linkedRuleIds: ["pol_17", "pol_09", "pol_10"],
      defaultShard: "constitution",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "nalsa", "nhrc"]),
      questions: [
        {
          id: "warrant",
          prompt: "Did police show a written court warrant or seizure order?",
          options: [
            { value: "no", label: "No warrant" },
            { value: "yes", label: "Yes, court warrant" }
          ]
        },
        {
          id: "arrested",
          prompt: "Have you been formally arrested in a registered FIR?",
          options: [
            { value: "no", label: "No, street stop" },
            { value: "yes", label: "Yes, arrested / FIR" }
          ]
        },
        {
          id: "passcode",
          prompt: "Are they forcing you to unlock your phone or share your passcode?",
          options: [
            { value: "yes", label: "Yes, forcing unlock" },
            { value: "no", label: "Only asking to inspect" }
          ]
        }
      ],
      evaluate: function (answers) {
        var warrant = answers.warrant || "no";
        var arrested = answers.arrested || "no";
        var passcode = answers.passcode || "yes";
        var hl = pickHelplines(["police", "nalsa", "nhrc"]);

        if (warrant === "no" && arrested === "no") {
          return makeVerdict("illegal", {
            headline: "Police cannot randomly stop you and search your phone or WhatsApp chats without a court warrant.",
            explanation: "Your smartphone holds private personal data protected by the Fundamental Right to Privacy under Article 21. Without a judicial warrant or formal seizure in a registered case, forcing you to unlock your phone or scroll through chats is unconstitutional.",
            keyLaw: "Constitution of India Art. 21 & Art. 20(3); K.S. Puttaswamy v. Union of India (2017) 10 SCC 1; BNSS ss. 94 & 105",
            whatToSay: "Officer, I respect your duty, but under Article 21 and the Puttaswamy Supreme Court ruling, I cannot unlock my private phone without a written court warrant or formal seizure memo.",
            actionSteps: [
              "Keep your phone locked and politely note the officer's name, badge number, and station.",
              "If they insist on seizing the device, demand a written seizure memo (panchnama) and mandatory audio-video recording under BNSS s. 105.",
              "Inform a family member or lawyer immediately and file a written complaint with the SP/DCP or State Human Rights Commission."
            ],
            doNot: "Do not physically push the officer or delete messages in panic, and do not share your passcode voluntarily during a random check.",
            rtiSuggested: true,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (warrant === "yes" && passcode === "no") {
          return makeVerdict("conditional", {
            headline: "With a valid court warrant, police may seize the device only by following strict written and video procedures.",
            explanation: "A judicial warrant authorizes lawful seizure of specific evidence, not casual street browsing. Under BNSS s. 105, police must record the search and seizure on audio-video, prepare a signed list of seized items, and give you a copy.",
            keyLaw: "BNSS ss. 94, 105 & 185; Constitution of India Art. 21 & Art. 20(3)",
            whatToSay: "Please show me the court warrant and record the seizure on video with a signed seizure memo under BNSS Section 105 before taking my device.",
            actionSteps: [
              "Read the warrant carefully to verify the court name, case number, and date.",
              "Insist on a signed seizure memo listing the phone's IMEI, model, and condition, plus BNSS s. 105 video recording.",
              "Contact a lawyer immediately to move the Magistrate for proper custody and release of the device."
            ],
            doNot: "Do not hand over your phone without taking a signed copy of the seizure memo.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Even with an FIR or warrant, forcing you to reveal your password raises strong protection against self-incrimination.",
          explanation: "Police may lawfully seize a device only with a signed panchnama and mandatory video recording under BNSS s. 105. Under Article 20(3), you cannot be compelled to be a witness against yourself, and you have the right to consult a lawyer before giving any password.",
          keyLaw: "Constitution of India Art. 20(3) & Art. 22(1); BNSS ss. 38, 94 & 105",
          whatToSay: "I want to exercise my right to consult my lawyer under Article 22(1) and BNSS Section 38 before answering questions or unlocking my device.",
          actionSteps: [
            "Ask for the exact FIR number and police station details in writing.",
            "Call your lawyer or NALSA legal aid (15100) before unlocking any device or signing any statement.",
            "Ensure any device seizure is recorded on video with a signed copy of the seizure memo."
          ],
          doNot: "Do not sign any blank paper or confession, and do not unlock your phone without legal advice.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 2. Self-Defence / Hitting Back */
    {
      id: "self_defence",
      title: "Self-Defence and Fighting Back",
      triggers: [
        "self defence", "self defense", "hit someone", "hitting back", "fight back",
        "private defence", "private defense", "punch back", "beat attacker",
        "defend myself", "defending myself", "intruder", "slap back"
      ],
      linkedRuleIds: ["pol_15"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "nalsa"]),
      questions: [
        {
          id: "imminent",
          prompt: "Is the physical attack happening right now (or about to happen immediately)?",
          options: [
            { value: "yes", label: "Yes, immediate attack" },
            { value: "no", label: "No, attack already ended" }
          ]
        },
        {
          id: "force",
          prompt: "What level of force is used to stop the attacker?",
          options: [
            { value: "proportional", label: "Minimum force to stop them" },
            { value: "lethal", label: "Weapon or life-threatening force" }
          ]
        },
        {
          id: "attacker",
          prompt: "Who is the person you are defending against?",
          options: [
            { value: "private", label: "Private attacker / intruder" },
            { value: "police", label: "Uniformed police on duty" }
          ]
        }
      ],
      evaluate: function (answers) {
        var imminent = answers.imminent || "yes";
        var force = answers.force || "proportional";
        var attacker = answers.attacker || "private";
        var hl = pickHelplines(["police", "nalsa"]);

        if (imminent === "no") {
          return makeVerdict("illegal", {
            headline: "No - hitting someone after an attack has already ended is illegal retaliation, not self-defence.",
            explanation: "Under BNS s. 40, the right of private defence begins only when a reasonable fear of danger arises and ends the exact moment the danger stops. Chasing or striking an attacker who has retreated makes you legally liable for assault or hurt.",
            keyLaw: "Bharatiya Nyaya Sanhita (BNS) 2023 ss. 37(4), 40 & 115 (old IPC ss. 99, 102 & 323)",
            whatToSay: "I am stepping back and calling 112 right now; please do not come near me.",
            actionSteps: [
              "Move to a safe place and call 112 immediately to report the attack.",
              "Get a Medico-Legal Case (MLC) injury report at a government hospital if you were hurt.",
              "Preserve CCTV footage, witness contacts, and photos of injuries for your FIR."
            ],
            doNot: "Do not chase the attacker or hit them after they stop or run away.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (attacker === "police") {
          return makeVerdict("illegal", {
            headline: "No - you generally have no right of private defence against a public servant acting on lawful duty.",
            explanation: "Under BNS s. 37(1), fighting back against a uniformed police officer acting in good faith under colour of office is illegal unless their act causes a reasonable fear of death or grievous hurt. Assaulting an on-duty officer attracts serious criminal charges under BNS s. 132.",
            keyLaw: "Bharatiya Nyaya Sanhita (BNS) 2023 ss. 37(1) & 132 (old IPC ss. 99 & 353)",
            whatToSay: "Officer, I am not resisting; please state the legal ground for this action on record.",
            actionSteps: [
              "Keep your hands visible, stay calm, and ask bystanders to record from a safe distance.",
              "If subjected to illegal police brutality, get an immediate MLC medical examination before a Magistrate.",
              "File a formal complaint with the SP/DCP, Magistrate, and State Human Rights Commission."
            ],
            doNot: "Do not grab, push, or strike a uniformed officer during a stop or arrest.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (force === "lethal") {
          return makeVerdict("conditional", {
            headline: "Lethal or weapon force is allowed ONLY if you reasonably fear death, grievous hurt, rape, kidnapping, acid attack, or night break-in.",
            explanation: "BNS ss. 38 and 41 allow causing death only against seven grave threats (death, grievous hurt, rape, unnatural lust, kidnapping, wrongful confinement with no rescue, or acid attack) and specific violent property crimes like robbery or house-breaking at night. Using lethal force against a minor slap or shove is a crime.",
            keyLaw: "Bharatiya Nyaya Sanhita (BNS) 2023 ss. 37(4), 38 & 41 (old IPC ss. 99, 100 & 103)",
            whatToSay: "Back off right now - I am calling 112 and defending myself.",
            actionSteps: [
              "Use only the minimum force needed to escape the threat and stop immediately once safe.",
              "Call 112 yourself first so your self-defence account is recorded immediately.",
              "Speak to a criminal lawyer before giving a detailed statement to police."
            ],
            doNot: "Do not continue hitting or using a weapon once the threat is neutralized.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("legal", {
          headline: "Yes - Indian law legally allows you to use proportional force to defend yourself, others, or your property from an imminent attack.",
          explanation: "Under BNS ss. 34 to 44, nothing done in the lawful exercise of private defence is an offence when there is no time to seek police help. You may block, push, or strike back with strictly proportional force only until the threat stops.",
          keyLaw: "Bharatiya Nyaya Sanhita (BNS) 2023 ss. 34-44 (old IPC ss. 96-106); Darshan Singh v. State of Punjab (2010) 2 SCC 333",
          whatToSay: "Stop attacking me and step back - I am defending myself and calling 112.",
          actionSteps: [
            "Stop using force the instant the attacker backs off or you can safely escape.",
            "Call 112 immediately and file a timely complaint so you are on record as the victim.",
            "Note witnesses and nearby CCTV cameras to prove the other person attacked first."
          ],
          doNot: "Do not use more force than necessary or continue hitting once the attacker retreats.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 3. Traffic Police Taking Keys / Cash / DigiLocker */
    {
      id: "traffic_keys",
      title: "Traffic Police Taking Keys, Cash, or Rejecting DigiLocker",
      triggers: [
        "bike keys", "car keys", "vehicle keys", "snatched keys", "took my keys",
        "took keys", "traffic police", "traffic cop", "digilocker", "mparivahan",
        "challan", "towing", "cash bribe traffic", "helmet fine"
      ],
      linkedRuleIds: ["rto_03", "rto_02", "rto_01", "rto_04", "rto_06", "rto_10"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "antiCorruption"]),
      questions: [
        {
          id: "action",
          prompt: "What did the traffic officer do?",
          options: [
            { value: "keys", label: "Snatched bike/car keys" },
            { value: "cash", label: "Demanded cash without receipt" },
            { value: "digilocker", label: "Rejected DigiLocker / mParivahan" }
          ]
        },
        {
          id: "receipt",
          prompt: "Did they issue an official e-Challan or written seizure memo?",
          options: [
            { value: "no", label: "No receipt or memo" },
            { value: "yes", label: "Yes, official e-Challan" }
          ]
        }
      ],
      evaluate: function (answers) {
        var action = answers.action || "keys";
        var receipt = answers.receipt || "no";
        var hl = pickHelplines(["police", "antiCorruption"]);

        if (action === "keys") {
          return makeVerdict("illegal", {
            headline: "No - traffic police have zero legal authority to snatch your bike or car keys.",
            explanation: "The Motor Vehicles Act 1988 does not empower any traffic constable or officer to pull keys from your ignition or deflate tyres. Vehicle detention is permitted only in specific statutory cases under MV Act s. 207 with a written seizure memo.",
            keyLaw: "Motor Vehicles Act 1988 ss. 130, 200 & 207; Central Motor Vehicles Rules (CMVR) 1989",
            whatToSay: "Sir, I am cooperating and showing my documents. Please return my keys and issue a proper e-Challan if there is a violation.",
            actionSteps: [
              "Record the interaction calmly from a safe distance and note the officer's name plate and buckle number.",
              "Show your Driving Licence and RC in DigiLocker or mParivahan.",
              "Report illegal key snatching to the city Traffic Police helpline, 112, or DCP Traffic with video proof."
            ],
            doNot: "Do not speed away, abuse the officer, or pay cash without an official receipt.",
            rtiSuggested: false,
            bribeSuggested: true,
            helplines: hl
          });
        }

        if (action === "digilocker") {
          return makeVerdict("illegal", {
            headline: "No - traffic police cannot reject valid Driving Licence or RC shown in DigiLocker or mParivahan.",
            explanation: "Under Rule 139 of the Central Motor Vehicles Rules (amended 2018) read with Section 4 of the IT Act 2000, electronic documents in DigiLocker or mParivahan are 100% legally valid equivalents of physical originals.",
            keyLaw: "Central Motor Vehicles Rules (CMVR) Rule 139; Information Technology Act 2000 s. 4; MV Act s. 130",
            whatToSay: "Under CMVR Rule 139 and MoRTH advisory, DigiLocker and mParivahan documents are legally valid originals; please verify them here.",
            actionSteps: [
              "Open the live DigiLocker or mParivahan app (not just a phone gallery screenshot).",
              "If they still issue a challan for 'no documents', do not pay cash - contest it online in Virtual Traffic Court with your DigiLocker proof.",
              "File a grievance with the State Transport Department / Traffic Police portal."
            ],
            doNot: "Do not pay an unofficial cash settlement just to avoid a false document challan.",
            rtiSuggested: false,
            bribeSuggested: true,
            helplines: hl
          });
        }

        if (action === "cash" && receipt === "no") {
          return makeVerdict("illegal", {
            headline: "No - demanding cash on the spot without an official e-Challan or receipt is illegal bribery.",
            explanation: "Only officers authorized by the State Government (typically ASI/SI rank and above) can compound traffic offences under MV Act s. 200, and every fine MUST have an official machine receipt or digital e-Challan. Taking cash without a receipt is punishable under Prevention of Corruption Act s. 7.",
            keyLaw: "Motor Vehicles Act 1988 s. 200; Prevention of Corruption Act 1988 s. 7",
            whatToSay: "Please issue an official e-Challan on the Parivahan portal; I will pay the lawful fine online with a receipt.",
            actionSteps: [
              "Refuse cash payment and insist on a digital e-Challan linked to your vehicle number.",
              "Note the officer's badge number, location, and time.",
              "Report the bribe demand to Anti-Corruption Helpline 1064 or the state Traffic Police vigilance handle."
            ],
            doNot: "Do not offer or hand over cash without an official government receipt.",
            rtiSuggested: false,
            bribeSuggested: true,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "An official e-Challan by an authorized officer is valid if a real violation occurred, and you can contest it if wrong.",
          explanation: "If you received a proper Parivahan e-Challan with photo/camera proof for an actual traffic offence, pay it online within the due date. If the challan is wrong, photo-less, or issued twice the same day for the same helmet/document offence, you have the right to dispute it.",
          keyLaw: "Motor Vehicles Act 1988 ss. 177, 200 & 207; Parivahan e-Challan Dispute Rules",
          whatToSay: "Thank you for the official e-Challan; I will verify it on Parivahan and pay or contest it through the official portal.",
          actionSteps: [
            "Check the challan photo, timestamp, and section on echallan.parivahan.gov.in.",
            "If inaccurate, raise a grievance on the Parivahan portal or contest it in Virtual Traffic Court / Lok Adalat.",
            "Keep your receipt saved so you are not fined twice for the same offence on the same day."
          ],
          doNot: "Do not ignore a genuine court-sent e-Challan past the deadline.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 4. Drunk Driving Breathalyser */
    {
      id: "drunk_driving",
      title: "Drunk Driving and Breathalyser Limit",
      triggers: [
        "drunk driving", "breathalyser", "breathalyzer", "drink and drive",
        "alcohol limit", "30 mg", "30mg", "drunk test", "smell alcohol"
      ],
      linkedRuleIds: ["rto_12"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "nalsa"]),
      questions: [
        {
          id: "test_type",
          prompt: "How did police decide you were drunk?",
          options: [
            { value: "smell", label: "Only by smell / guess (no machine)" },
            { value: "machine", label: "Breathalyser test done" }
          ]
        },
        {
          id: "reading",
          prompt: "Was a fresh sealed mouthpiece used and reading above 30 mg/100 ml?",
          options: [
            { value: "no_or_below", label: "No fresh pipe or below 30 mg" },
            { value: "above", label: "Yes, above 30 mg/100 ml" }
          ]
        }
      ],
      evaluate: function (answers) {
        var testType = answers.test_type || "smell";
        var reading = answers.reading || "no_or_below";
        var hl = pickHelplines(["police", "nalsa"]);

        if (testType === "smell") {
          return makeVerdict("illegal", {
            headline: "No - police cannot fine or book you for drunk driving based only on smell without a breathalyser or blood test.",
            explanation: "Under Section 185 of the Motor Vehicles Act 1988, drunk driving requires scientific proof via a calibrated breathalyser (s. 203) or laboratory blood test (s. 204) showing alcohol exceeding 30 mg per 100 ml of blood. Visual guesswork or smell alone does not satisfy the law.",
            keyLaw: "Motor Vehicles Act 1988 ss. 185, 203 & 204",
            whatToSay: "Officer, under MV Act Sections 185 and 203, please conduct a proper breathalyser test with a fresh sealed mouthpiece or a hospital blood test.",
            actionSteps: [
              "Insist politely on a calibrated breathalyser test with a fresh disposable mouthpiece.",
              "Ask for the printed reading slip showing the exact mg/100 ml figure, date, and time.",
              "If booked without a test, record the facts and contest the challan in Traffic Court."
            ],
            doNot: "Do not refuse a lawful breathalyser test with a fresh pipe, as refusal under s. 203 can lead to arrest without warrant.",
            rtiSuggested: false,
            bribeSuggested: true,
            helplines: hl
          });
        }

        if (reading === "no_or_below") {
          return makeVerdict("illegal", {
            headline: "No - a reading at or below 30 mg/100 ml, or a test without a fresh sealed mouthpiece, cannot sustain a drunk driving charge.",
            explanation: "MV Act s. 185 is triggered only when blood alcohol exceeds 30 mg per 100 ml. Reusing mouthpieces contaminates readings and violates hygiene norms; you also have the right to request a confirming lab blood test under s. 204.",
            keyLaw: "Motor Vehicles Act 1988 ss. 185, 203 & 204",
            whatToSay: "My reading is within the 30 mg/100 ml statutory limit (or the pipe was unsealed); please give me the printed slip or arrange a blood test under Section 204.",
            actionSteps: [
              "Take a clear photo of the breathalyser screen and printed slip showing the reading.",
              "If the machine appears uncalibrated or faulty, request an immediate medical blood test.",
              "Contest any wrongful challan in Virtual Traffic Court with your photo proof."
            ],
            doNot: "Do not pay cash on the spot to settle a disputed or below-limit reading.",
            rtiSuggested: false,
            bribeSuggested: true,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Driving above 30 mg/100 ml is an offence, though police must still follow lawful court challan procedures.",
          explanation: "Exceeding 30 mg/100 ml violates MV Act s. 185 and carries a court fine up to Rs. 10,000 and/or up to 6 months imprisonment for a first offence. Even so, police cannot demand a cash bribe or beat you; they must issue a proper court challan and written vehicle seizure memo if detaining the vehicle.",
          keyLaw: "Motor Vehicles Act 1988 ss. 185, 203 & 207",
          whatToSay: "I will cooperate with the lawful court challan process; please provide the printed breathalyser slip and written vehicle memo.",
          actionSteps: [
            "Collect the printed breathalyser slip and official court challan copy.",
            "Arrange a sober driver or cab to get home safely.",
            "Appear before the Traffic Magistrate on the given date or consult a lawyer."
          ],
          doNot: "Do not drive further, argue aggressively, or pay an illegal cash bribe.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 5. Arrest Without Warrant / Woman After Sunset */
    {
      id: "arrest_warrant",
      title: "Arrest Without Warrant or Late-Night Arrest",
      triggers: [
        "arrest without warrant", "arrested without warrant", "arrest woman",
        "woman after sunset", "sunset arrest", "24 hours", "24 hour",
        "bnss 35", "41a notice", "arrest notice", "police custody", "illegal arrest"
      ],
      linkedRuleIds: ["pol_03", "pol_04", "pol_05", "pol_06", "pol_08", "pol_18"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "nalsa", "women", "nhrc"]),
      questions: [
        {
          id: "woman_night",
          prompt: "Is a woman being arrested after sunset and before sunrise?",
          options: [
            { value: "no", label: "No" },
            { value: "yes", label: "Yes, woman at night" }
          ]
        },
        {
          id: "notice",
          prompt: "For an offence up to 7 years jail, did police serve a written BNSS s. 35(3) notice?",
          options: [
            { value: "no", label: "No written notice" },
            { value: "yes", label: "Yes, written notice served" }
          ]
        },
        {
          id: "magistrate",
          prompt: "Has the person been held over 24 hours without seeing a Magistrate?",
          options: [
            { value: "no", label: "No, under 24 hours" },
            { value: "yes", label: "Yes, over 24 hours" }
          ]
        }
      ],
      evaluate: function (answers) {
        var womanNight = answers.woman_night || "no";
        var notice = answers.notice || "no";
        var magistrate = answers.magistrate || "no";
        var hl = pickHelplines(["police", "nalsa", "women", "nhrc"]);

        if (magistrate === "yes") {
          return makeVerdict("illegal", {
            headline: "No - holding anyone beyond 24 hours without producing them before a Magistrate is strictly illegal.",
            explanation: "Article 22(2) of the Constitution and BNSS s. 58 mandate that every arrested person must be produced before the nearest Judicial Magistrate within 24 hours (excluding journey time). Unlawful detention beyond 24 hours violates fundamental rights.",
            keyLaw: "Constitution of India Art. 22(2); BNSS 2023 ss. 58 & 47-48; D.K. Basu v. State of West Bengal (1997)",
            whatToSay: "Under Article 22(2) and BNSS Section 58, detention past 24 hours without a Magistrate's order is illegal; please produce the detainee in court immediately.",
            actionSteps: [
              "Contact a lawyer or NALSA Free Legal Aid (15100) right away.",
              "File an urgent application before the Judicial Magistrate or a Habeas Corpus writ in the High Court.",
              "Demand the arrest memo showing exact time of arrest and call 112 / SP control room to log the detention."
            ],
            doNot: "Do not wait passively past 24 hours or sign backdated arrest memos.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (womanNight === "yes") {
          return makeVerdict("illegal", {
            headline: "No - police cannot arrest a woman after sunset and before sunrise without a Magistrate's prior written permission.",
            explanation: "Under BNSS s. 43(5), arresting a woman between sunset and sunrise is strictly prohibited except in exceptional circumstances where a woman police officer obtains prior written permission from a Judicial Magistrate of the First Class.",
            keyLaw: "BNSS 2023 s. 43(5) (old CrPC s. 46(4)); Constitution of India Art. 21",
            whatToSay: "Under BNSS Section 43(5), a woman cannot be arrested after sunset without a woman officer and a Magistrate's prior written order. Please show the Magistrate's order.",
            actionSteps: [
              "Ask to see the Judicial Magistrate's written permission and confirm a woman police officer is present.",
              "Call Women Helpline 181, 112, and a lawyer immediately.",
              "Record the time and officers' names and report any violation to the Magistrate and NHRC."
            ],
            doNot: "Do not go alone to a police station at night with male officers without a Magistrate's order and a family member/lawyer.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (notice === "no") {
          return makeVerdict("illegal", {
            headline: "No - for offences punishable up to 7 years, police cannot automatically arrest without a written BNSS s. 35(3) notice.",
            explanation: "Under BNSS s. 35(3) and binding Supreme Court rulings (Arnesh Kumar; Satender Kumar Antil), police must first serve a written appearance notice (not a WhatsApp threat) for offences up to 7 years jail. Arresting without recorded necessity is illegal and makes officers liable for contempt.",
            keyLaw: "BNSS 2023 ss. 35(3), 47 & 48; Arnesh Kumar v. State of Bihar (2014) 8 SCC 273; Satender Kumar Antil (2022)",
            whatToSay: "For an offence up to 7 years, please serve a written BNSS Section 35(3) notice as required by the Arnesh Kumar Supreme Court judgment; I will cooperate.",
            actionSteps: [
              "Ask for the exact FIR number, sections invoked, and a written BNSS s. 35(3) notice.",
              "Immediately inform a family member/friend (your right under BNSS s. 48) and call a lawyer.",
              "If arrest is threatened unlawfully, apply for Anticipatory Bail under BNSS s. 482."
            ],
            doNot: "Do not ignore a genuine written notice, and do not sign any confession statement.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "If you received a valid written BNSS s. 35(3) notice, comply with it to stay protected from arrest.",
          explanation: "Under BNSS s. 35(5), as long as you appear and cooperate with a written s. 35(3) notice, police cannot arrest you unless they record specific written reasons why arrest is necessary. You also have the right to meet your lawyer during interrogation under BNSS s. 38.",
          keyLaw: "BNSS 2023 ss. 35(3)-(6) & 38; Constitution of India Art. 22(1)",
          whatToSay: "I am complying with your written BNSS Section 35(3) notice and cooperating fully with the investigation.",
          actionSteps: [
            "Take a photocopy of the notice and consult a lawyer before appearing.",
            "Keep written acknowledgement of every appearance you make at the station.",
            "Ask your lawyer whether to file for Anticipatory Bail under BNSS s. 482 as an added safeguard."
          ],
          doNot: "Do not skip the scheduled appearance date without informing the investigating officer in writing.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 6. Police Refusing FIR / Zero FIR */
    {
      id: "fir_refusal",
      title: "Police Refusing to Register FIR or Zero FIR",
      triggers: [
        "refuse fir", "refusing fir", "not filing fir", "not registering fir",
        "zero fir", "wrong jurisdiction", "police station refused", "file fir",
        "fir copy", "police not taking complaint"
      ],
      linkedRuleIds: ["pol_01", "pol_02"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "nalsa", "women"]),
      questions: [
        {
          id: "reason",
          prompt: "Why did the police refuse to file your FIR?",
          options: [
            { value: "jurisdiction", label: "Said wrong area / jurisdiction" },
            { value: "refused", label: "Simply refused or pushed compromise" }
          ]
        },
        {
          id: "serious",
          prompt: "Does the complaint involve a serious (cognizable) crime like theft, assault, fraud, or threat?",
          options: [
            { value: "yes", label: "Yes, serious crime" },
            { value: "no", label: "Minor / purely civil dispute" }
          ]
        }
      ],
      evaluate: function (answers) {
        var reason = answers.reason || "refused";
        var serious = answers.serious || "yes";
        var hl = pickHelplines(["police", "nalsa", "women"]);

        if (serious === "yes" && reason === "jurisdiction") {
          return makeVerdict("illegal", {
            headline: "No - police cannot refuse an FIR saying the crime happened in another police station's area.",
            explanation: "Under BNSS s. 173(1), every police station is legally bound to register a Zero FIR regardless of where the offence occurred, give you a free copy immediately, and transfer the FIR to the station with jurisdiction. Refusal is a breach of statutory duty.",
            keyLaw: "BNSS 2023 s. 173(1) & (2) (Zero FIR); Lalita Kumari v. Govt. of UP (2014) 2 SCC 1",
            whatToSay: "Under BNSS Section 173(1), you are required to register a Zero FIR regardless of jurisdiction and give me a free copy.",
            actionSteps: [
              "Submit a signed written complaint and ask for a stamped receiving diary number.",
              "If still refused, send the complaint by Registered Post or email to the SP/DCP under BNSS s. 173(4).",
              "You can also file an e-FIR on your state police portal or approach the Judicial Magistrate under BNSS s. 175(3)."
            ],
            doNot: "Do not leave the police station without either the FIR copy or a written complaint proof.",
            rtiSuggested: true,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (serious === "yes") {
          return makeVerdict("illegal", {
            headline: "No - police cannot refuse to register an FIR when your complaint discloses a cognizable offence.",
            explanation: "The Supreme Court in Lalita Kumari (2014) and BNSS s. 173 make FIR registration mandatory for cognizable offences. Police must also hand you a free copy of the FIR immediately under BNSS s. 173(2).",
            keyLaw: "BNSS 2023 ss. 173(1)-(4) & 175(3); Lalita Kumari v. Govt. of UP (2014) 2 SCC 1; BNS s. 199",
            whatToSay: "My written complaint discloses a cognizable offence. Under BNSS Section 173 and Lalita Kumari, registration of an FIR is mandatory.",
            actionSteps: [
              "Send your written complaint immediately to the Superintendent of Police / DCP by Registered Post and email under BNSS s. 173(4).",
              "File an online complaint on your State Police citizen portal to create a timestamped trail.",
              "If no FIR is filed, apply to the Judicial Magistrate under BNSS s. 175(3) for a court-ordered FIR."
            ],
            doNot: "Do not accept a verbal promise to 'look into it' without a written diary entry or FIR number.",
            rtiSuggested: true,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "For minor (non-cognizable) or civil disputes, police do not file an FIR but must log a Daily Diary / NCR entry.",
          explanation: "Under BNSS s. 174, if an offence is non-cognizable, police must enter the substance in the Non-Cognizable Report (NCR) register and refer you to the Magistrate. Purely civil or contract disputes are resolved through Civil or Consumer Courts.",
          keyLaw: "BNSS 2023 s. 174 (old CrPC s. 155)",
          whatToSay: "If this is non-cognizable, please record an NCR under BNSS Section 174 and give me a copy for court.",
          actionSteps: [
            "Obtain a copy of the NCR / Daily Diary entry from the police station.",
            "For civil, consumer, or money disputes, send a written legal notice and file before the appropriate Civil/Consumer Court.",
            "Consult NALSA Free Legal Aid (15100) if you need help drafting a Magistrate complaint."
          ],
          doNot: "Do not fabricate criminal allegations to convert a civil dispute into an FIR.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 7. Filming / Recording Police */
    {
      id: "record_police",
      title: "Filming or Recording On-Duty Police",
      triggers: [
        "record police", "recording police", "film police", "filming police",
        "video police", "video of police", "shoot video police", "record cop",
        "record traffic police", "film public official", "record govt officer"
      ],
      linkedRuleIds: ["pol_16", "pol_17"],
      defaultShard: "constitution",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "nalsa", "nhrc"]),
      questions: [
        {
          id: "place",
          prompt: "Where are you recording?",
          options: [
            { value: "public", label: "Public road or public office" },
            { value: "restricted", label: "Military / courtroom / prohibited zone" }
          ]
        },
        {
          id: "interfering",
          prompt: "Are you physically obstructing the officer's duty?",
          options: [
            { value: "no", label: "No, standing at safe distance" },
            { value: "yes", label: "Yes, blocking / interfering" }
          ]
        }
      ],
      evaluate: function (answers) {
        var place = answers.place || "public";
        var interfering = answers.interfering || "no";
        var hl = pickHelplines(["police", "nalsa", "nhrc"]);

        if (place === "restricted") {
          return makeVerdict("illegal", {
            headline: "No - recording inside prohibited military areas, courtrooms, or restricted security zones is not allowed.",
            explanation: "While public streets are open, restricted defence zones (Official Secrets Act 1923), active courtrooms (without judicial permission), and notified prohibited premises legally bar photography and video recording.",
            keyLaw: "Official Secrets Act 1923 s. 3; High Court Courtroom Rules",
            whatToSay: "I understand this is a restricted zone and I am putting my phone away immediately.",
            actionSteps: [
              "Stop recording immediately in prohibited or courtroom areas.",
              "Use written representations or official RTI applications instead of covert filming inside restricted zones."
            ],
            doNot: "Do not secretly film inside military installations, airports' security checkpoints, or courtrooms.",
            rtiSuggested: true,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (interfering === "yes") {
          return makeVerdict("illegal", {
            headline: "No - physically blocking or interfering with an officer on duty is illegal, even while recording.",
            explanation: "You may record public officials in public spaces, but thrusting a phone into an officer's face or obstructing a lawful arrest/check can attract prosecution under BNS s. 221 for obstructing a public servant.",
            keyLaw: "Bharatiya Nyaya Sanhita (BNS) 2023 s. 221 (old IPC s. 186); Constitution Art. 19(1)(a)",
            whatToSay: "I am stepping back to a safe distance so I do not interfere with your work.",
            actionSteps: [
              "Step back several feet immediately and keep your voice calm.",
              "Continue recording quietly without blocking movement or touching anyone."
            ],
            doNot: "Do not block police vehicles, shove a camera in someone's face, or shout abuses.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("legal", {
          headline: "Yes - recording on-duty police or public officials in a public place without obstructing them is legally allowed.",
          explanation: "No Indian law prohibits citizens from filming public servants performing official duties in public spaces, and peaceful documentation is protected under Article 19(1)(a). Police have no authority to snatch your phone or force you to delete footage without a court order.",
          keyLaw: "Constitution of India Art. 19(1)(a) & Art. 21; Bombay HC (Ravindra v. State of Maharashtra, 2022 - police station not a prohibited place under OSA)",
          whatToSay: "Officer, I am standing at a safe distance in a public place and recording peacefully for my own safety without obstructing your duty.",
          actionSteps: [
            "Stay calm, keep a respectful distance, and enable automatic cloud backup if possible.",
            "If an officer snatches your phone or forces deletion, note their badge number and complain to the SP/DCP.",
            "Avoid filming private bystanders' faces or minors unnecessarily."
          ],
          doNot: "Do not obstruct the officer's work or edit footage misleadingly before sharing.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 8. Landlord Keeping Security Deposit / Eviction */
    {
      id: "landlord_deposit",
      title: "Landlord Keeping Security Deposit or Illegal Eviction",
      triggers: [
        "security deposit", "landlord deposit", "landlord keeping", "landlord not returning",
        "house owner deposit", "illegal eviction", "cut water", "cut electricity",
        "locked my flat", "tenant eviction", "pg deposit", "broker advance"
      ],
      linkedRuleIds: ["inst_06", "inst_16", "inst_18"],
      defaultShard: "central",
      defaultJuris: "STATE",
      helplines: pickHelplines(["police", "consumer", "nalsa"]),
      questions: [
        {
          id: "issue",
          prompt: "What is your landlord doing?",
          options: [
            { value: "deposit", label: "Refusing to return security deposit" },
            { value: "eviction", label: "Cutting water/power or locking gate" }
          ]
        },
        {
          id: "agreement",
          prompt: "Do you have a rent agreement, bank transfers, or WhatsApp proof?",
          options: [
            { value: "yes", label: "Yes, written / payment proof" },
            { value: "no", label: "No formal agreement" }
          ]
        }
      ],
      evaluate: function (answers) {
        var issue = answers.issue || "deposit";
        var agreement = answers.agreement || "yes";
        var hl = pickHelplines(["police", "consumer", "nalsa"]);

        if (issue === "eviction") {
          return makeVerdict("illegal", {
            headline: "No - a landlord cannot cut your water or electricity, change locks, or throw you out without a court eviction order.",
            explanation: "Under state Rent Control Acts and Transfer of Property Act s. 108, even if there is a rent dispute, a landlord must follow due legal process through a Rent Authority or Civil Court. Cutting essential utilities or locking you out is illegal harassment and wrongful restraint.",
            keyLaw: "Transfer of Property Act 1882 s. 108; State Rent Control Acts; BNS s. 126 (wrongful restraint)",
            whatToSay: "Cutting essential utilities or locking me out without a court order is illegal. Please restore access immediately or I will call 112 and approach the Rent Authority.",
            actionSteps: [
              "Record video proof of the locked gate or disconnected electricity/water meter.",
              "Call 112 for immediate police assistance to restore peaceful possession and utilities.",
              "File an urgent restoration/injunction application before the local Rent Authority or Civil Court."
            ],
            doNot: "Do not break property destructively or pay cash without written receipts.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (agreement === "yes") {
          return makeVerdict("illegal", {
            headline: "No - a landlord cannot arbitrarily keep your security deposit without itemized proof of unpaid rent or actual damage.",
            explanation: "Your security deposit is refundable trust money under the Transfer of Property Act and Indian Contract Act. Landlords cannot deduct arbitrary painting charges or keep the full deposit for normal wear and tear after you vacate.",
            keyLaw: "Indian Contract Act 1872 ss. 73-74; Transfer of Property Act 1882 s. 108; State Rent / Tenancy Acts",
            whatToSay: "I have handed over the keys and cleared all dues. Please refund my security deposit within 7 days or share itemized bills for any genuine damage.",
            actionSteps: [
              "Take a timestamped walkthrough video of the empty flat and get written/WhatsApp confirmation of key handover.",
              "Send a formal written demand notice (email + Registered Post) giving 15 days to refund the deposit.",
              "If unpaid, file a recovery claim before the Rent Authority, Consumer Commission (if broker/co-living platform), or Civil Court (Order 37 summary suit)."
            ],
            doNot: "Do not hand back keys without taking video proof of the flat's condition and written handover acknowledgement.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Even without a formal agreement, UPI/bank transfer records and chats can prove your deposit claim.",
          explanation: "Lack of a stamped lease does not let a landlord pocket your deposit, but you need documentary evidence of payment and tenancy. Bank statements, UPI receipts, and WhatsApp chats are admissible electronic evidence under BSA 2023.",
          keyLaw: "Indian Contract Act 1872 s. 70; Bharatiya Sakshya Adhiniyam (BSA) 2023 s. 63",
          whatToSay: "Here are my bank transfer proofs for the security deposit; please confirm the refund date in writing.",
          actionSteps: [
            "Download bank/UPI statements showing the deposit transfer and export WhatsApp chats with the landlord.",
            "Send a polite written message asking them to confirm the deposit amount so their reply creates a written admission.",
            "Send a formal legal notice and pursue recovery via Rent Authority or Civil Court."
          ],
          doNot: "Do not make future rent or deposit payments in undocumented cash.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 9. Landlord Entering Flat Without Notice */
    {
      id: "landlord_entry",
      title: "Landlord Entering Rented Flat Without Permission",
      triggers: [
        "landlord enter", "landlord entering", "entered my flat", "duplicate key",
        "enter without permission", "landlord came inside", "owner entered flat",
        "landlord privacy", "pg owner enter"
      ],
      linkedRuleIds: ["inst_06", "inst_13"],
      defaultShard: "central",
      defaultJuris: "STATE",
      helplines: pickHelplines(["police", "women", "nalsa"]),
      questions: [
        {
          id: "notice",
          prompt: "Did the landlord give prior notice and get your permission?",
          options: [
            { value: "no", label: "No notice or permission" },
            { value: "yes", label: "Yes, agreed visit time" }
          ]
        },
        {
          id: "emergency",
          prompt: "Was there an immediate emergency like fire, gas leak, or burst pipe?",
          options: [
            { value: "no", label: "No emergency" },
            { value: "yes", label: "Yes, urgent emergency" }
          ]
        }
      ],
      evaluate: function (answers) {
        var notice = answers.notice || "no";
        var emergency = answers.emergency || "no";
        var hl = pickHelplines(["police", "women", "nalsa"]);

        if (notice === "no" && emergency === "no") {
          return makeVerdict("illegal", {
            headline: "No - a landlord cannot enter your rented flat without prior notice and your consent.",
            explanation: "Once a flat is leased to you, you hold the legal right to exclusive possession and quiet enjoyment under Transfer of Property Act s. 108(c) and privacy under Article 21. Entering with a spare key without permission is illegal and can amount to criminal house-trespass under BNS s. 329.",
            keyLaw: "Transfer of Property Act 1882 s. 108(c); Bharatiya Nyaya Sanhita (BNS) 2023 s. 329; Constitution Art. 21",
            whatToSay: "As a tenant, I have the legal right to privacy and quiet enjoyment. Please do not enter the flat without prior written notice and my consent.",
            actionSteps: [
              "Send a clear written message (WhatsApp/email) objecting to the unauthorized entry so there is a timestamped record.",
              "If repeated or if you feel unsafe (especially for women tenants), call 112 / 181 and file a police complaint for house-trespass (BNS s. 329).",
              "Keep a security latch inside while at home and request written notice (typically 24 hours) for any inspection."
            ],
            doNot: "Do not ignore repeated unannounced entries with spare keys.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (emergency === "yes") {
          return makeVerdict("legal", {
            headline: "Yes - emergency entry to prevent immediate danger like a fire, gas leak, or flooding is permitted.",
            explanation: "Property owners may enter in a genuine life-or-property emergency when the tenant cannot be reached in time. Even then, the landlord should inform you immediately and not inspect personal belongings.",
            keyLaw: "Transfer of Property Act 1882 s. 108; State Tenancy Acts",
            whatToSay: "Thank you for handling the emergency; please let me know immediately whenever urgent access is needed.",
            actionSteps: [
              "Ask for a quick message confirming what repair was done and when they left.",
              "Check your flat and belongings once you return."
            ],
            doNot: "Do not leave unresolved gas or water leaks unaddressed.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("legal", {
          headline: "Yes - a scheduled daytime inspection with prior notice and your consent is legally allowed.",
          explanation: "Standard tenancy laws and lease agreements allow landlords to inspect the premises or conduct repairs at a mutually agreed daytime hour after giving reasonable prior notice.",
          keyLaw: "Transfer of Property Act 1882 s. 108(m); State Rent Control Acts",
          whatToSay: "The scheduled time works for me; I will be present during the inspection.",
          actionSteps: [
            "Confirm the date and time window in writing.",
            "Be present during the visit or authorize someone you trust."
          ],
          doNot: "Do not refuse reasonable scheduled repair inspections indefinitely.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 10. Employer Withholding Salary / F&F / Relieving Letter */
    {
      id: "unpaid_salary",
      title: "Employer Withholding Salary, F&F, or Relieving Letter",
      triggers: [
        "unpaid salary", "not paying salary", "withholding salary", "salary not paid",
        "full and final", "fnf", "relieving letter", "experience letter",
        "pf not deposited", "epf", "form 16", "employer salary", "wages unpaid",
        "salary", "wages"
      ],
      linkedRuleIds: ["inst_07", "inst_08", "inst_11", "inst_12", "tax_06"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["epfo", "nalsa"]),
      questions: [
        {
          id: "what",
          prompt: "What is your employer withholding?",
          options: [
            { value: "salary", label: "Earned salary / F&F payout" },
            { value: "letter", label: "Relieving letter / PF / Form 16" }
          ]
        },
        {
          id: "worked",
          prompt: "Did you complete the work and serve the agreed notice?",
          options: [
            { value: "yes", label: "Yes, completed work / notice" },
            { value: "no", label: "Left early / notice disputed" }
          ]
        }
      ],
      evaluate: function (answers) {
        var what = answers.what || "salary";
        var worked = answers.worked || "yes";
        var hl = pickHelplines(["epfo", "nalsa"]);

        if (worked === "yes") {
          return makeVerdict("illegal", {
            headline: "No - an employer cannot withhold earned salary, F&F settlement, PF, or Form 16 after you completed your work.",
            explanation: "Under the Payment of Wages Act / Code on Wages 2019 and state Shops & Establishments Acts, earned wages must be paid on time without unauthorized deductions. Deducting PF or TDS without depositing it is a criminal offence under the EPF Act 1952 and Income Tax Act 1961.",
            keyLaw: "Payment of Wages Act 1936 / Code on Wages 2019; State Shops & Establishments Acts; EPF Act 1952 s. 14; Income Tax Act s. 203",
            whatToSay: "I have completed my work and handover. Please release my earned dues and relieving documents in writing within 7 working days.",
            actionSteps: [
              "Send a polite, itemized email to HR and Payroll listing unpaid days, F&F amount, and handover proof.",
              "File an online grievance on the Ministry of Labour SAMADHAN portal (samadhan.labour.gov.in) or with your State Labour Commissioner.",
              "For missing PF, complain on EPFiGMS (epfigms.gov.in); for missing Form 16/TDS, complain to the Income Tax Assessing Officer."
            ],
            doNot: "Do not resign verbally without an email trail, and do not delete work emails proving your attendance and handover.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (what === "letter") {
          return makeVerdict("conditional", {
            headline: "Even in a notice dispute, an employer cannot withhold your original certificates, PF, or Form 16.",
            explanation: "While an employer may seek contractual notice-pay adjustment strictly per your signed offer letter, statutory entitlements like EPF withdrawal, Form 16 for deducted TDS, and original educational certificates can never be held hostage.",
            keyLaw: "Indian Contract Act 1872 s. 74; EPF Act 1952; Income Tax Act s. 203",
            whatToSay: "I am willing to settle any lawful contractual notice shortfall on a clear written statement, and request my statutory PF, Form 16, and relieving letter.",
            actionSteps: [
              "Ask HR in writing for an itemized F&F calculation showing earned salary minus contractual notice shortfall.",
              "Offer to settle any valid shortfall via bank transfer in exchange for written confirmation of your relieving letter.",
              "If HR demands arbitrary penalties or threatens fake absconding tags, escalate to the Labour Commissioner."
            ],
            doNot: "Do not ignore HR emails; keep every offer to settle in writing.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Your employer can adjust only contractual notice pay - they cannot forfeit all earned salary arbitrarily.",
          explanation: "If you left before completing the agreed notice period, the employer may deduct only the proportionate notice-pay shortfall stated in your contract. Any remaining earned wages for days actually worked must still be paid.",
          keyLaw: "Payment of Wages Act 1936 / Code on Wages 2019; Indian Contract Act 1872 s. 74",
          whatToSay: "Please share an itemized full-and-final statement showing my earned wages and any contractual notice adjustment.",
          actionSteps: [
            "Review your signed offer letter for the exact notice-period and buyout clause.",
            "Demand a written F&F statement by email and pay/receive the net balance.",
            "File a claim on the SAMADHAN portal or Labour Commissioner if earned wages are wrongfully forfeited."
          ],
          doNot: "Do not walk out without sending a written resignation and handover email.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 11. Notice Period / Employment Bond */
    {
      id: "notice_period_bond",
      title: "3-Month Notice Period or Employment Bond Penalty",
      triggers: [
        "notice period", "3 months notice", "three months notice", "employment bond",
        "training bond", "service bond", "bond penalty", "blank cheque employer",
        "resign bond", "company bond"
      ],
      linkedRuleIds: ["inst_10", "inst_09", "inst_11"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["epfo", "nalsa"]),
      questions: [
        {
          id: "demand",
          prompt: "What is your employer forcing or demanding?",
          options: [
            { value: "bond", label: "Huge bond penalty (Rs. 1-10 lakh)" },
            { value: "notice", label: "Forcing 3-month notice / refusing buyout" },
            { value: "docs", label: "Keeping original degree / blank cheque" }
          ]
        },
        {
          id: "training",
          prompt: "Did the company spend provable external money on specialized training for you?",
          options: [
            { value: "no", label: "No external paid training" },
            { value: "yes", label: "Yes, paid certified training" }
          ]
        }
      ],
      evaluate: function (answers) {
        var demand = answers.demand || "bond";
        var training = answers.training || "no";
        var hl = pickHelplines(["epfo", "nalsa"]);

        if (demand === "docs") {
          return makeVerdict("illegal", {
            headline: "No - an employer cannot seize your original marksheets/degrees or force signed blank cheques.",
            explanation: "Holding an employee's original educational certificates or blank security cheques as leverage to block resignation is unlawful coercion and an illegal restraint on livelihood under Indian Contract Act s. 27 and Article 21.",
            keyLaw: "Indian Contract Act 1872 s. 27; Constitution of India Art. 19(1)(g) & Art. 21",
            whatToSay: "Retaining my original educational certificates or blank cheques is not permitted under Indian law; please return them immediately against a receipt.",
            actionSteps: [
              "Send a written email demanding return of your original documents within 7 days.",
              "If a blank cheque was taken under coercion, instruct your bank in writing to stop payment on that cheque number and record the reason.",
              "File a complaint with the Labour Commissioner and local police if originals are still withheld."
            ],
            doNot: "Do not hand over original degree certificates or sign blank/undated cheques to any employer.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (demand === "bond" && training === "no") {
          return makeVerdict("illegal", {
            headline: "No - a punitive employment bond with no actual external training expenditure is legally unenforceable.",
            explanation: "Under Indian Contract Act ss. 27 and 74 and High Court rulings (Sicpa India; Toshniwal Brothers), employers cannot enforce arbitrary Rs. 1-10 lakh penalties for routine on-the-job onboarding. Courts allow recovery only of actual, proven external training loss.",
            keyLaw: "Indian Contract Act 1872 ss. 27 & 74; Sicpa India Ltd. v. Manas Pratim Deb (Delhi HC)",
            whatToSay: "Under Section 74 of the Indian Contract Act, a punitive bond without provable external training expenditure is unenforceable; please share actual third-party invoices if claiming any cost.",
            actionSteps: [
              "Ask HR in writing for itemized third-party invoices proving specialized training expenditure.",
              "Reply calmly in writing to any legal notice citing Contract Act ss. 27 and 74 through a lawyer.",
              "Do not panic over threatening HR emails - an employer must prove actual loss in civil court."
            ],
            doNot: "Do not pay lakhs in panic without verifying actual legal liability with a lawyer.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (demand === "bond" && training === "yes") {
          return makeVerdict("conditional", {
            headline: "An employer can claim only reasonable, proportionate reimbursement of proven external training cost - not a punitive penalty.",
            explanation: "Under Indian Contract Act s. 74, if the employer actually paid a third party for specialized certification or overseas training, they may claim reasonable compensation proportional to the remaining bond period, never an arbitrary multi-lakh penalty.",
            keyLaw: "Indian Contract Act 1872 s. 74; Vijaya Bank v. Prashant B. Narnaware (SC 2025)",
            whatToSay: "Please provide third-party invoices for the specialized training so we can calculate a fair pro-rata reimbursement for the remaining period.",
            actionSteps: [
              "Request official third-party training invoices and verify the pro-rata remaining period.",
              "Negotiate a written full-and-final settlement with a clean relieving letter.",
              "Consult a labour lawyer before paying any disputed sum."
            ],
            doNot: "Do not pay an arbitrary penalty amount higher than proven actual training cost.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "A signed notice period is binding as a contract term, but an employer cannot physically stop you from resigning or forfeit earned wages.",
          explanation: "If you signed a 60- or 90-day notice clause, check whether your contract permits notice-pay buyout. Even if buyout is subject to management approval, no employer can force bonded labour; their remedy is limited to contractual notice pay.",
          keyLaw: "Indian Contract Act 1872 ss. 27 & 74; Specific Relief Act 1963 s. 14 (no forced personal service)",
          whatToSay: "I am resigning formally and request either an early release via notice-pay buyout as per policy or a clear handover plan.",
          actionSteps: [
            "Check your offer letter for the exact notice-buyout wording.",
            "Submit your resignation by email and offer a structured handover to negotiate early release.",
            "Ensure all earned salary for days worked is accounted for in your F&F statement."
          ],
          doNot: "Do not abscond without written communication, as it can complicate future background checks.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 12. College Keeping Original Marksheets */
    {
      id: "college_marksheet",
      title: "College Keeping Original Marksheets or Certificates",
      triggers: [
        "marksheet", "marksheets", "original certificate", "original certificates",
        "college keeping", "college refused", "tc", "transfer certificate",
        "ugc refund", "college fee refund", "degree original"
      ],
      linkedRuleIds: ["inst_01", "inst_19"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["consumer", "nalsa"]),
      questions: [
        {
          id: "institution",
          prompt: "What type of institution is holding your originals?",
          options: [
            { value: "college", label: "College / University (UGC / AICTE)" },
            { value: "coaching", label: "Coaching / Private Institute" }
          ]
        },
        {
          id: "reason",
          prompt: "Why are they refusing to return your documents?",
          options: [
            { value: "fee_or_dropout", label: "Demanding full future course fee" },
            { value: "verification", label: "Brief admission verification" }
          ]
        }
      ],
      evaluate: function (answers) {
        var reason = answers.reason || "fee_or_dropout";
        var hl = pickHelplines(["consumer", "nalsa"]);

        if (reason === "verification") {
          return makeVerdict("conditional", {
            headline: "Institutions may inspect originals briefly in your presence, but must return them immediately after verification.",
            explanation: "Under UGC guidelines, colleges may compare your original 10th/12th marksheets against self-attested photocopies on the spot during admission, then hand the originals back right away. Keeping them in custody for months is strictly barred.",
            keyLaw: "UGC Notification on Refund of Fees & Non-Retention of Original Certificates (Oct 2018)",
            whatToSay: "Please verify my originals against these self-attested copies right now and return the originals as mandated by UGC rules.",
            actionSteps: [
              "Carry self-attested photocopies along with originals to admission counselling.",
              "If asked to leave originals overnight, demand a written signed receipt stating the exact return date."
            ],
            doNot: "Do not leave original marksheets with any college without a signed acknowledgement receipt.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("illegal", {
          headline: "No - NO college, university, or coaching institute can keep your original marksheets or demand future-year fees to return them.",
          explanation: "The UGC Notification (2018) and AICTE Approval Process Handbook strictly prohibit educational institutions from retaining original certificates or forcing students who withdraw to pay remaining years' fees. Colleges violating this risk losing UGC grants and affiliation.",
          keyLaw: "UGC Notification on Fee Refund & Non-Retention of Original Certificates (2018); AICTE Norms; Consumer Protection Act 2019",
          whatToSay: "Under the mandatory UGC 2018 Notification, retaining original certificates or demanding future-year fees is illegal. Please return my originals today.",
          actionSteps: [
            "Submit a written application to the Principal/Registrar citing the UGC 2018 Notification and take a stamped receipt.",
            "File an immediate grievance on UGC e-Samadhaan (samadhaan.ugc.ac.in), AICTE portal, and National Consumer Helpline (1915).",
            "For urgent admission deadlines, file a Consumer Complaint or High Court writ petition for immediate release."
          ],
          doNot: "Do not pay unlawful future-year fees just to get your own original marksheets back.",
          rtiSuggested: true,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 13. Private School Forcing Books/Uniforms */
    {
      id: "school_books",
      title: "Private School Forcing Books or Uniforms From One Shop",
      triggers: [
        "school books", "school uniform", "school forcing", "private school",
        "buy books from school", "cbse books", "school shop", "school fee"
      ],
      linkedRuleIds: ["cons_03", "cons_04"],
      defaultShard: "central",
      defaultJuris: "STATE",
      helplines: pickHelplines(["consumer"]),
      questions: [
        {
          id: "forcing",
          prompt: "Is the school forcing you to buy books/uniforms only from its campus shop or one tied vendor?",
          options: [
            { value: "yes", label: "Yes, forcing one shop / vendor" },
            { value: "no", label: "Only gave a list (buy anywhere)" }
          ]
        },
        {
          id: "overcharging",
          prompt: "Are they charging above printed MRP or refusing an itemized GST bill?",
          options: [
            { value: "yes", label: "Yes, above MRP / no bill" },
            { value: "no", label: "At MRP with bill" }
          ]
        }
      ],
      evaluate: function (answers) {
        var forcing = answers.forcing || "yes";
        var overcharging = answers.overcharging || "no";
        var hl = pickHelplines(["consumer"]);

        if (forcing === "yes") {
          return makeVerdict("illegal", {
            headline: "No - private schools cannot force parents to buy books, stationery, or uniforms from the school shop or a single tied vendor.",
            explanation: "CBSE Affiliation Bye-Laws, CBSE circulars, and State Education Department orders strictly bar schools from commercializing book and uniform sales or coercing parents into buying from one shop. Forcing tied purchases is also an unfair trade practice under the Consumer Protection Act 2019.",
            keyLaw: "CBSE Circulars on Commercialization (2017/2023); Consumer Protection Act 2019 s. 2(47); RTE Act 2009",
            whatToSay: "Please share the complete ISBN book list and uniform specification so I can purchase them from the open market as permitted by CBSE and State rules.",
            actionSteps: [
              "Keep a screenshot or copy of the school circular/WhatsApp message forcing a specific vendor.",
              "Complain to the District Education Officer (DEO), CBSE Affiliation grievance portal, and National Consumer Helpline (1915).",
              "File a collective parent representation to protect your child from any retaliation."
            ],
            doNot: "Do not pay cash without an itemized bill if forced to purchase.",
            rtiSuggested: true,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (overcharging === "yes") {
          return makeVerdict("illegal", {
            headline: "No - selling books or uniforms above printed MRP or refusing an itemized bill is illegal.",
            explanation: "Charging above printed MRP violates the Legal Metrology (Packaged Commodities) Rules 2011, and refusing a proper receipt/bill is an unfair trade practice under Consumer Protection Act 2019 s. 2(47).",
            keyLaw: "Legal Metrology (Packaged Commodities) Rules 2011 Rule 18; Consumer Protection Act 2019 s. 2(47)",
            whatToSay: "Please charge strictly as per the printed MRP and provide an itemized bill.",
            actionSteps: [
              "Take a clear photo of the printed MRP and the slip/amount demanded.",
              "Report the overcharging to National Consumer Helpline (1915) and the State Legal Metrology controller."
            ],
            doNot: "Do not throw away the receipt or price tag.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("legal", {
          headline: "Yes - sharing a standard book list and uniform design that you can buy from any shop is legally allowed.",
          explanation: "Schools may prescribe NCERT/board syllabus books and a uniform pattern as long as parents are free to purchase them from any open-market shop at fair MRP.",
          keyLaw: "CBSE Affiliation Bye-Laws; State Education Rules",
          whatToSay: "Thank you for the book list; I will buy the books from the open market.",
          actionSteps: [
            "Check that NCERT or approved syllabus titles are listed clearly.",
            "Buy from any bookstore or online store offering standard MRP."
          ],
          doNot: "Do not hesitate to ask for the full title/publisher list in writing.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 14. Hospital Holding Dead Body / Refusing Emergency Care */
    {
      id: "hospital_body",
      title: "Hospital Holding Dead Body or Refusing Emergency Care",
      triggers: [
        "dead body", "hospital body", "hospital bill", "hospital holding",
        "hospital detaining", "refusing emergency", "accident hospital",
        "medical records", "itemized bill", "hospital refused", "release body"
      ],
      linkedRuleIds: ["inst_02", "inst_05", "inst_20"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "ambulance", "consumer", "nhrc"]),
      questions: [
        {
          id: "situation",
          prompt: "What is the hospital doing right now?",
          options: [
            { value: "body", label: "Holding dead body / patient for bill" },
            { value: "emergency", label: "Refusing emergency care for advance" },
            { value: "records", label: "Refusing itemized bill / records" }
          ]
        },
        {
          id: "dispute",
          prompt: "Are they blocking release or treatment unless you pay cash immediately?",
          options: [
            { value: "yes", label: "Yes, blocking release / care" },
            { value: "no", label: "Only asking for billing discussion" }
          ]
        }
      ],
      evaluate: function (answers) {
        var situation = answers.situation || "body";
        var hl = pickHelplines(["police", "ambulance", "consumer", "nhrc"]);

        if (situation === "body") {
          return makeVerdict("illegal", {
            headline: "No - a hospital can NEVER detain a live patient or withhold a dead body over unpaid medical bills.",
            explanation: "Under the NHRC/MoHFW Charter of Patients' Rights, Article 21, and binding High Court rulings, detaining a patient or body for bill recovery is illegal wrongful confinement (BNS s. 127). The hospital must release the patient or body immediately and pursue any billing claim separately through civil process.",
            keyLaw: "Constitution of India Art. 21; NHRC/MoHFW Charter of Patients' Rights; BNS s. 127; Clinical Establishments Act 2010",
            whatToSay: "Withholding a patient or deceased body over a billing dispute is illegal under High Court orders and the Patients' Rights Charter. Please release the body immediately and give us an itemized bill.",
            actionSteps: [
              "Call 112 immediately and inform police that the hospital is unlawfully detaining a body/patient.",
              "Demand an itemized bill and complete medical records while clearly stating you will resolve any genuine billing dispute lawfully.",
              "File a complaint with the District Chief Medical Officer (CMO), State Medical Council, and NHRC (14433)."
            ],
            doNot: "Do not sign any blank promissory note or surrender original property papers under coercion.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (situation === "emergency") {
          return makeVerdict("illegal", {
            headline: "No - no hospital (public or private) can refuse emergency stabilizing treatment demanding advance money or police formalities.",
            explanation: "In Parmanand Katara v. Union of India (1989), the Supreme Court held that preserving human life is a paramount obligation under Article 21. Every hospital must stabilize an accident or critical emergency patient first without waiting for cash deposits or police clearance.",
            keyLaw: "Constitution of India Art. 21; Parmanand Katara v. Union of India (1989) 4 SCC 286; MV Act s. 134A (Good Samaritan)",
            whatToSay: "Under the Supreme Court's Parmanand Katara ruling, emergency stabilizing care cannot be denied for advance payment. Please treat the patient immediately.",
            actionSteps: [
              "Call 108 (Ambulance) and 112 immediately if a hospital turns away a critical patient.",
              "Record the hospital name, time, and the staff member refusing emergency care.",
              "Report the refusal to the District Health Officer (CMO), State Human Rights Commission, and Consumer Commission."
            ],
            doNot: "Do not delay moving the patient to the nearest willing emergency room while arguing.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("illegal", {
          headline: "No - hospitals cannot refuse your indoor medical records or an itemized bill breakdown.",
          explanation: "Under NMC/MCI Medical Ethics Regulation 1.3.2 and the Charter of Patients' Rights, every hospital must hand over copies of indoor medical records within 72 hours of a written request and provide a transparent itemized bill.",
          keyLaw: "MCI/NMC Professional Conduct Regulations 1.3.2; Charter of Patients' Rights; Consumer Protection Act 2019",
          whatToSay: "Under NMC Regulation 1.3.2, I am submitting a written request for complete indoor medical records within 72 hours and an itemized bill.",
          actionSteps: [
            "Submit a written request to the Medical Superintendent and take a stamped receipt.",
            "If denied past 72 hours, complain to the State Medical Council, District CMO, and National Consumer Helpline (1915)."
          ],
          doNot: "Do not pay a lump-sum bill without checking the itemized list of medicines, tests, and room charges.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 15. Cheque Bounce (NI Act s. 138) */
    {
      id: "cheque_bounce",
      title: "Cheque Bounced - Legal Notice & 15-Day Rule",
      triggers: [
        "cheque bounce", "cheque bounced", "check bounce", "check bounced",
        "dishonour", "dishonor", "section 138", "ni act", "bounced cheque"
      ],
      linkedRuleIds: ["bank_06"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["nalsa", "rbi"]),
      questions: [
        {
          id: "role",
          prompt: "Did you receive the bounced cheque, or did your own cheque bounce?",
          options: [
            { value: "receiver", label: "I received the bounced cheque" },
            { value: "issuer", label: "My cheque bounced" }
          ]
        },
        {
          id: "days",
          prompt: "Has it been less than 30 days since the bank return memo?",
          options: [
            { value: "within30", label: "Yes, within 30 days" },
            { value: "over30", label: "Over 30 days passed" }
          ]
        }
      ],
      evaluate: function (answers) {
        var role = answers.role || "receiver";
        var days = answers.days || "within30";
        var hl = pickHelplines(["nalsa", "rbi"]);

        if (role === "receiver" && days === "within30") {
          return makeVerdict("legal", {
            headline: "Yes - you have a strong criminal and recovery remedy under Section 138 of the Negotiable Instruments Act.",
            explanation: "Act fast on the strict statutory clock: you MUST send a written legal demand notice within 30 days of receiving the bank's Cheque Return Memo. The issuer then gets 15 days to pay; if they fail to pay, you must file a Magistrate complaint within 30 days after those 15 days expire.",
            keyLaw: "Negotiable Instruments Act 1881 ss. 138, 142 & 143A (up to 20% interim compensation)",
            whatToSay: "Your cheque has been dishonoured by the bank. Please clear the full amount immediately, failing which I am issuing a statutory Section 138 legal notice.",
            actionSteps: [
              "Keep the original bounced cheque and the stamped bank Return Memo safely.",
              "Have a lawyer send a formal Section 138 demand notice by Registered Post AD / Speed Post within 30 days of the return memo.",
              "If unpaid 15 days after delivery of the notice, file a Section 138 complaint before the Judicial Magistrate within the next 30 days."
            ],
            doNot: "Do not miss the strict 30-day notice window after the bank return memo.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (role === "receiver" && days === "over30") {
          return makeVerdict("conditional", {
            headline: "If 30 days passed after the return memo, check whether the cheque is still within 3 months of its date or file a civil recovery suit.",
            explanation: "A Section 138 criminal complaint requires a notice within 30 days of the return memo. However, if the cheque is still within its 3-month validity date, you may re-present it to the bank to start a fresh 30-day cycle, OR file a fast civil summary suit under CPC Order 37 within 3 years.",
            keyLaw: "Negotiable Instruments Act 1881 s. 138; Code of Civil Procedure Order 37 (Summary Suit)",
            whatToSay: "Please settle the pending cheque amount promptly so we avoid formal court recovery proceedings.",
            actionSteps: [
              "Check the date on the cheque: if under 3 months old, consult a lawyer about re-presenting it.",
              "If older than 3 months, file a civil summary recovery suit under CPC Order 37 (valid for 3 years).",
              "Preserve all invoices, agreements, and WhatsApp acknowledgements of the debt."
            ],
            doNot: "Do not alter or overwrite the date on a cheque yourself.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "A bounced cheque becomes a criminal offence under NI Act s. 138 ONLY if you fail to pay within 15 days of receiving a legal demand notice.",
          explanation: "Section 138 carries up to 2 years imprisonment and/or a fine up to twice the cheque amount. If you pay the full cheque amount within 15 days of receiving the payee's written notice, NO criminal offence is made out.",
          keyLaw: "Negotiable Instruments Act 1881 ss. 138 & 147 (compoundable offence)",
          whatToSay: "I want to resolve this cheque amount promptly; please confirm your bank details and written receipt for settlement.",
          actionSteps: [
            "Check if you have received a written Section 138 legal notice and note the exact delivery date.",
            "If the debt is genuine, pay via bank transfer within 15 days and take a written settlement receipt.",
            "If the cheque was misused or was a disputed security cheque, send a prompt written reply through a lawyer."
          ],
          doNot: "Do not ignore a Section 138 legal notice or court summons, as non-appearance can trigger a bailable/non-bailable warrant.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 16. Wrong UPI / Cyber Scam */
    {
      id: "wrong_upi",
      title: "UPI Sent to Wrong Account or Cyber Scam",
      triggers: [
        "wrong upi", "upi wrong", "wrong account", "upi scam", "upi fraud",
        "cyber fraud", "cyber scam", "sent money wrong", "money stolen upi",
        "unauthorized transaction", "bank account freeze", "online scam"
      ],
      linkedRuleIds: ["bank_02", "bank_07"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["cyber", "rbi", "police"]),
      questions: [
        {
          id: "cause",
          prompt: "How did the money leave your account?",
          options: [
            { value: "unauthorized", label: "Unauthorized fraud / hack / scam" },
            { value: "mistake", label: "I typed the wrong UPI ID / number" }
          ]
        },
        {
          id: "timing",
          prompt: "When did the transaction happen?",
          options: [
            { value: "recent", label: "Within last 3 working days" },
            { value: "later", label: "More than 3 days ago" }
          ]
        }
      ],
      evaluate: function (answers) {
        var cause = answers.cause || "unauthorized";
        var timing = answers.timing || "recent";
        var hl = pickHelplines(["cyber", "rbi", "police"]);

        if (cause === "unauthorized" && timing === "recent") {
          return makeVerdict("legal", {
            headline: "Yes - you have ZERO liability for unauthorized bank/UPI fraud reported within 3 working days (where you did not share OTP/PIN).",
            explanation: "Under the RBI Customer Protection Circular (July 2017), if money is stolen due to third-party breach or bank lapse and you report it within 3 working days, the bank must shadow-credit the amount within 10 working days. Call 1930 immediately during the golden hour to freeze the fraudster's account.",
            keyLaw: "RBI Circular DBR.No.Leg.BC.78/09.07.005/2017-18 (Zero Liability); Payment and Settlement Systems Act 2007",
            whatToSay: "I am reporting an unauthorized electronic transaction within 3 working days under RBI Zero Liability rules. Please freeze the trail and log my dispute reference number.",
            actionSteps: [
              "Call National Cybercrime Helpline 1930 RIGHT NOW and file on cybercrime.gov.in with the UTR/transaction ID.",
              "Notify your bank immediately via helpline, app, and email to create a timestamped report within 3 working days.",
              "If the bank refuses reversal past 30 days, escalate free on RBI CMS (cms.rbi.org.in / 14448)."
            ],
            doNot: "Do not call unverified customer-care numbers found on search engines or install screen-sharing apps.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (cause === "mistake") {
          return makeVerdict("conditional", {
            headline: "For a self-typed wrong UPI transfer, raise a bank/NPCI dispute immediately - keeping mistaken money is unlawful.",
            explanation: "While RBI zero-liability covers unauthorized fraud rather than user typos, the recipient has NO legal right to keep money sent by mistake under Indian Contract Act s. 72 (unjust enrichment) and BNS s. 314 (dishonest misappropriation). Your bank can initiate a wrong-credit recall with the beneficiary's bank.",
            keyLaw: "Indian Contract Act 1872 s. 72; BNS 2023 s. 314; NPCI UPI Dispute Redressal Mechanism",
            whatToSay: "I mistakenly transferred funds to the wrong UPI ID. Please raise a Wrong Credit Recall / NPCI UDIR dispute with the beneficiary bank immediately.",
            actionSteps: [
              "Raise an immediate dispute in your UPI app AND on NPCI's UPI Dispute Redressal portal (npci.org.in) with the 12-digit UTR number.",
              "Submit a written request at your home bank branch asking them to send a recall notice to the recipient's bank.",
              "If the recipient refuses to return the money, file a police complaint for criminal misappropriation (BNS s. 314) and/or civil recovery."
            ],
            doNot: "Do not share your UPI PIN or scan any 'refund QR code' sent by strangers.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Report the fraud immediately on 1930 and to your bank - delayed reporting still qualifies for capped liability or recovery.",
          explanation: "Under RBI rules, reporting between 4 and 7 working days caps your liability (Rs. 5,000 to Rs. 25,000 depending on account type), and cybercrime police can still trace and freeze funds if reported promptly on 1930 and cybercrime.gov.in.",
          keyLaw: "RBI Circular DBR.No.Leg.BC.78/09.07.005/2017-18; Information Technology Act 2000",
          whatToSay: "Please register my formal unauthorized transaction dispute in writing and give me a complaint reference number.",
          actionSteps: [
            "Register the complaint on cybercrime.gov.in and call 1930 with full UTR and bank statement details.",
            "Submit a written dispute to your bank's Nodal Officer.",
            "Escalate to RBI Ombudsman (cms.rbi.org.in / 14448) if the bank does not resolve it within 30 days."
          ],
          doNot: "Do not pay any 'recovery agent' promising to hack back stolen money.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 17. Bank Minimum Balance Negative Penalty / Recovery Agent Harassment */
    {
      id: "bank_mab_recovery",
      title: "Bank Minimum Balance Penalty or Recovery Agent Harassment",
      triggers: [
        "minimum balance", "mab", "negative balance", "recovery agent",
        "loan recovery", "bank harassment", "credit card recovery", "emi harassment",
        "bank penalty", "zero balance", "cibil", "property deed bank"
      ],
      linkedRuleIds: ["bank_01", "bank_06", "bank_08", "bank_09"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["rbi", "police", "cyber"]),
      questions: [
        {
          id: "issue",
          prompt: "What is the bank or recovery agent doing?",
          options: [
            { value: "recovery", label: "Recovery agent threatening / harassing" },
            { value: "negative", label: "Bank making savings balance negative" }
          ]
        },
        {
          id: "harassment",
          prompt: "Are they calling before 8 AM / after 7 PM, threatening you, or contacting family/office?",
          options: [
            { value: "yes", label: "Yes, off-hours / threats / shaming" },
            { value: "no", label: "No, only polite daytime reminders" }
          ]
        }
      ],
      evaluate: function (answers) {
        var issue = answers.issue || "recovery";
        var harassment = answers.harassment || "yes";
        var hl = pickHelplines(["rbi", "police", "cyber"]);

        if (issue === "negative") {
          return makeVerdict("illegal", {
            headline: "No - a bank cannot turn your savings account balance negative solely because of Minimum Average Balance (MAB) penalties.",
            explanation: "Under the RBI Circular on Levy of Penal Charges on Non-Maintenance of Minimum Balances (Nov 2014), banks must give 1 month's prior notice before charging MAB fees and MUST ensure the balance does not turn negative solely due to non-maintenance charges.",
            keyLaw: "RBI Circular DBOD.Dir.BC.47/13.03.00/2014-15; Banking Regulation Act 1949 s. 35A",
            whatToSay: "Under RBI's November 2014 directive, a savings account cannot be pushed into a negative balance solely due to minimum-balance charges. Please reverse the negative charges immediately.",
            actionSteps: [
              "Email your bank's Grievance Redressal Officer citing the RBI 2014 Minimum Balance Circular.",
              "If you want a zero-balance account, request conversion to a Basic Savings Bank Deposit Account (BSBDA).",
              "If unresolved within 30 days, file a free complaint on RBI CMS (cms.rbi.org.in / 14448)."
            ],
            doNot: "Do not pay unlawful negative MAB arrears just to close an inactive savings account.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (harassment === "yes") {
          return makeVerdict("illegal", {
            headline: "No - loan recovery agents CANNOT call before 8 AM or after 7 PM, threaten you, or shame you to family or colleagues.",
            explanation: "Under the RBI Fair Practices Code and RBI Circular on Outsourcing of Financial Services / Recovery Agents (Aug 2022), intimidation, abusive calls, off-hours contact, or calling relatives/employers is strictly illegal. The bank/NBFC is directly vicariously liable for its agents' misconduct.",
            keyLaw: "RBI Circular DOR.ORG.REC.65/21.04.158/2022-23 (Recovery Agents); BNS s. 351 (criminal intimidation)",
            whatToSay: "I am recording this call. Under RBI's August 2022 Recovery Agent guidelines, threats, off-hours calls, and contacting my relatives or workplace are illegal. Give me your name, agency, and authorization ID.",
            actionSteps: [
              "Record abusive calls, save screenshots/messages, and ask for the agent's official authorization letter and ID card.",
              "Send a written complaint to the bank/NBFC's Principal Nodal Officer and immediately file on RBI CMS (cms.rbi.org.in / 14448).",
              "If threatened with violence or visited aggressively, call 112 and file a police complaint for criminal intimidation (BNS s. 351)."
            ],
            doNot: "Do not let unverified recovery agents enter your home or take your vehicle without a valid court/SARFAESI order.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Polite daytime reminders (8 AM - 7 PM) by authorized agents are allowed, and you can request restructuring if facing hardship.",
          explanation: "Banks and NBFCs may remind borrowers about overdue EMIs between 8 AM and 7 PM through authorized staff carrying ID cards, while respecting privacy and dignity. Loan default is a civil matter, not a reason for harassment.",
          keyLaw: "RBI Fair Practices Code; RBI Recovery Agent Guidelines 2022",
          whatToSay: "Please communicate with me only between 8 AM and 7 PM in writing; I would like to discuss a lawful repayment or restructuring plan with the bank.",
          actionSteps: [
            "Email the bank directly to request an updated statement or EMI restructuring / One-Time Settlement (OTS).",
            "Make all payments strictly to official bank loan accounts, never to an agent's personal UPI."
          ],
          doNot: "Do not hand cash to any recovery agent without an official bank-verified receipt.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 18. Builder Delaying Flat Possession / RERA */
    {
      id: "builder_delay",
      title: "Builder Delaying Flat Possession or Refusing RERA Interest",
      triggers: [
        "builder delay", "builder delaying", "flat possession", "rera",
        "occupancy certificate", "soft possession", "builder refund",
        "delayed flat", "apartment possession", "real estate builder"
      ],
      linkedRuleIds: ["land_08"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["consumer", "nalsa"]),
      questions: [
        {
          id: "oc",
          prompt: "Has the builder obtained a valid Occupancy Certificate (OC)?",
          options: [
            { value: "no", label: "No OC / forcing soft possession" },
            { value: "yes", label: "Yes, OC obtained" }
          ]
        },
        {
          id: "goal",
          prompt: "What remedy do you want?",
          options: [
            { value: "refund", label: "Cancel & get full refund + interest" },
            { value: "stay", label: "Keep flat + monthly delay interest" }
          ]
        }
      ],
      evaluate: function (answers) {
        var oc = answers.oc || "no";
        var goal = answers.goal || "refund";
        var hl = pickHelplines(["consumer", "nalsa"]);

        if (oc === "no" && goal === "refund") {
          return makeVerdict("illegal", {
            headline: "No - if a builder misses the agreed possession date or lacks an OC, they cannot refuse a full RERA refund with interest.",
            explanation: "Under Section 18(1) of RERA 2016 and Supreme Court rulings (Newtech Promoters 2021; Imperia Structures 2020), homebuyers have an unqualified statutory right to withdraw from a delayed project and get 100% of their money back with prescribed interest plus compensation.",
            keyLaw: "Real Estate (Regulation and Development) Act (RERA) 2016 ss. 18(1) & 19(4); Newtech Promoters v. State of UP (SC 2021)",
            whatToSay: "Under RERA Section 18(1), because possession is delayed beyond the agreed date without an Occupancy Certificate, I am exercising my right to a full refund with statutory interest.",
            actionSteps: [
              "Send a written refund demand notice citing RERA s. 18(1) along with your Builder-Buyer Agreement and payment receipts.",
              "File an online complaint with your State RERA Authority (or NCDRC/Consumer Commission for compensation).",
              "Refuse to sign any one-sided cancellation waiver that deducts forfeiture charges."
            ],
            doNot: "Do not accept 'soft possession' for fit-outs without a valid Occupancy Certificate.",
            rtiSuggested: true,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (oc === "no") {
          return makeVerdict("illegal", {
            headline: "No - a builder cannot force 'soft possession' without an OC or deny monthly delay interest while you wait.",
            explanation: "Offering possession without an Occupancy Certificate is illegal under RERA s. 11(4)(b). Under RERA s. 18(1), if you choose to stay in the project, the builder MUST pay you interest for every month of delay until lawful possession with OC is handed over.",
            keyLaw: "RERA 2016 ss. 11(4)(b), 14(3) & 18(1); Samruddhi Co-op Housing Society (SC 2022)",
            whatToSay: "Possession without a valid Occupancy Certificate is unlawful under RERA. Please obtain the OC and credit my statutory monthly delay interest under Section 18(1).",
            actionSteps: [
              "Verify the project's OC status directly on your Municipal Corporation or State RERA website.",
              "File a State RERA complaint seeking monthly delay interest and an order directing the builder to secure the OC.",
              "Do not start paying full maintenance charges before lawful OC-backed possession."
            ],
            doNot: "Do not sign a 'full and final satisfaction' indemnity waiving your delay-interest claims.",
            rtiSuggested: true,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Once a valid OC is obtained, you should take possession within 2 months, while still keeping your right to past delay interest.",
          explanation: "Under RERA s. 19(10), buyers must take physical possession within 2 months of a valid OC-backed offer. However, taking possession does NOT erase your right to claim statutory interest for the prior delayed period or free structural defect repairs for 5 years under RERA s. 14(3).",
          keyLaw: "RERA 2016 ss. 14(3), 18(1) & 19(10)",
          whatToSay: "I am taking possession under protest without waiving my statutory claim for prior delay interest and defect-liability repairs.",
          actionSteps: [
            "Verify the Occupancy Certificate copy independently before signing handover.",
            "Write 'Accepted without prejudice to delay-interest and snag-list rights' on the handover sheet.",
            "Report any construction or seepage defects in writing within the 5-year defect-liability period."
          ],
          doNot: "Do not sign any clause surrendering your past delay-interest rights.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 19. Consumer: Service Charge / Flight / Fake Product */
    {
      id: "consumer_refund",
      title: "Restaurant Service Charge, Flight Cancellation, or Fake Product",
      triggers: [
        "service charge", "restaurant service", "hotel service charge",
        "flight cancelled", "flight cancellation", "airline refund", "credit shell",
        "fake product", "defective product", "no refund", "no return",
        "amazon refund", "flipkart refund", "open box", "overcharging mrp", "consumer"
      ],
      linkedRuleIds: ["cons_02", "cons_04", "cons_05", "cons_10", "cons_13", "cons_14"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["consumer"]),
      questions: [
        {
          id: "issue",
          prompt: "Which consumer problem are you facing?",
          options: [
            { value: "service_charge", label: "Restaurant forcing service charge" },
            { value: "flight", label: "Airline cancelled / denied boarding" },
            { value: "product", label: "Fake / defective item ('No Refund')" }
          ]
        },
        {
          id: "consent",
          prompt: "Was it forced, defective, or hidden from you?",
          options: [
            { value: "forced", label: "Yes, forced / defective / fake" },
            { value: "voluntary", label: "No, I changed my mind on a working item" }
          ]
        }
      ],
      evaluate: function (answers) {
        var issue = answers.issue || "service_charge";
        var consent = answers.consent || "forced";
        var hl = pickHelplines(["consumer"]);

        if (issue === "service_charge") {
          return makeVerdict("illegal", {
            headline: "No - restaurants and hotels cannot add a mandatory 'Service Charge' to your food bill by default.",
            explanation: "Under CCPA Guidelines 2022 (upheld by the Delhi High Court in March 2025) and the Consumer Protection Act 2019, tipping is strictly voluntary. Adding service charge automatically or refusing entry/service if you decline is an unfair trade practice.",
            keyLaw: "Consumer Protection Act 2019 s. 2(47); CCPA Guidelines (July 2022), upheld by Delhi HC (2025)",
            whatToSay: "Under CCPA Guidelines upheld by the Delhi High Court, service charge is completely voluntary. Please remove it and give me a revised bill.",
            actionSteps: [
              "Politely ask the manager to remove the service charge from the bill.",
              "If they refuse, pay under protest, keep the printed bill, and photograph the menu.",
              "File a 2-minute complaint on National Consumer Helpline (1915 / consumerhelpline.gov.in) for a refund and CCPA action."
            ],
            doNot: "Do not confuse GST (a mandatory government tax) with Service Charge (an optional restaurant fee).",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (issue === "flight") {
          return makeVerdict("illegal", {
            headline: "No - airlines cannot refuse a bank refund, force an expiring credit shell, or deny DGCA cancellation/denied-boarding compensation.",
            explanation: "Under DGCA Civil Aviation Requirements (CAR) Section 3 Series M Part IV, when an airline cancels a flight without timely notice or denies boarding due to overbooking, passengers are entitled to a full cash/bank refund (credit shell only if you choose it), meals/hotel care, and statutory compensation up to Rs. 10,000-20,000.",
            keyLaw: "DGCA CAR Section 3 Series M Part IV; Aircraft Rules 1937; Consumer Protection Act 2019",
            whatToSay: "Under DGCA CAR rules, I decline a credit shell and request an immediate full bank refund plus statutory compensation and meal care.",
            actionSteps: [
              "Keep your boarding pass, cancellation SMS/email, and expense receipts.",
              "File an immediate grievance on AirSewa (airsewa.gov.in) and National Consumer Helpline (1915).",
              "If unresolved within 14 days, file online on E-Daakhil (edaakhil.nic.in)."
            ],
            doNot: "Do not click 'Accept Credit Shell' if you want a full bank refund.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (consent === "forced") {
          return makeVerdict("illegal", {
            headline: "No - a 'No Refund / No Return' stamp on a bill is legally VOID for defective, fake, or misdescribed products.",
            explanation: "Under Section 2(47)(vii) of the Consumer Protection Act 2019, refusing to take back defective goods or refund money for deficient services is a statutory unfair trade practice regardless of what is printed on the invoice or Open-Box OTP screen.",
            keyLaw: "Consumer Protection Act 2019 ss. 2(47)(vii) & 35; E-Commerce Rules 2020",
            whatToSay: "Under Section 2(47) of the Consumer Protection Act 2019, 'No Refund' policies do not apply to defective or counterfeit goods. Please process my full refund.",
            actionSteps: [
              "Take unboxing photos/videos, save the invoice, and email the seller's Grievance Officer.",
              "Register a complaint on National Consumer Helpline (1915 / consumerhelpline.gov.in).",
              "If unresolved, file a zero-lawyer online consumer case on E-Daakhil (edaakhil.nic.in)."
            ],
            doNot: "Do not discard the original packaging, invoice, or delivery label.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "If an item is genuine and defect-free, returns depend on the seller's stated return policy.",
          explanation: "Consumer law protects you strictly against defects, counterfeit goods, wrong deliveries, and misleading ads. For a simple change of mind on a defect-free item, the seller's disclosed return window applies.",
          keyLaw: "Consumer Protection Act 2019; Consumer Protection (E-Commerce) Rules 2020",
          whatToSay: "Please confirm the applicable return or exchange window under your published policy.",
          actionSteps: [
            "Check the seller's return policy screenshot from the time of purchase.",
            "Request an exchange or store credit politely within the stated window."
          ],
          doNot: "Do not damage tags or packaging if you plan to request a voluntary exchange.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 20. Domestic Violence / Shared Household / Stridhan */
    {
      id: "domestic_violence",
      title: "Domestic Violence, Shared Household, and Stridhan",
      triggers: [
        "domestic violence", "husband beating", "in laws", "stridhan",
        "shared household", "thrown out of house", "matrimonial home",
        "dowry harassment", "pwdva", "husband abuse", "wife abuse"
      ],
      linkedRuleIds: ["pol_21"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["women", "police", "womenPolice", "nalsa"]),
      questions: [
        {
          id: "danger",
          prompt: "Are you or your children in immediate physical danger right now?",
          options: [
            { value: "yes", label: "Yes, immediate danger" },
            { value: "no", label: "No immediate attack" }
          ]
        },
        {
          id: "issue",
          prompt: "What are your husband or in-laws doing?",
          options: [
            { value: "evict", label: "Throwing me out of matrimonial home" },
            { value: "stridhan", label: "Keeping my jewellery / stridhan" },
            { value: "abuse", label: "Physical, verbal, or economic abuse" }
          ]
        }
      ],
      evaluate: function (answers) {
        var danger = answers.danger || "no";
        var issue = answers.issue || "abuse";
        var hl = pickHelplines(["women", "police", "womenPolice", "nalsa"]);

        if (danger === "yes") {
          return makeVerdict("illegal", {
            headline: "No - physical violence at home is a serious crime; call 112 or Women Helpline 181 right now for immediate protection.",
            explanation: "Domestic violence is punishable under BNS s. 85 and the Protection of Women from Domestic Violence Act 2005 (PWDVA). Police and Protection Officers have a legal duty to provide immediate rescue, shelter, medical care, and urgent Magistrate Protection Orders.",
            keyLaw: "Protection of Women from Domestic Violence Act (PWDVA) 2005 ss. 3 & 18; BNS 2023 s. 85",
            whatToSay: "I am facing domestic violence right now and need immediate police rescue and a Protection Officer.",
            actionSteps: [
              "Call 112 (Police) or 181 (Women Helpline) right now and move to a safe room or neighbour's home.",
              "Get a Medico-Legal Case (MLC) examination at a government hospital to document any injuries.",
              "Apply for an immediate ex-parte Protection Order and Residence Order before the Judicial Magistrate with free NALSA legal aid (15100)."
            ],
            doNot: "Do not stay in immediate physical danger hoping the violence will stop on its own.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (issue === "evict") {
          return makeVerdict("illegal", {
            headline: "No - your husband or in-laws CANNOT throw you out of your shared matrimonial household.",
            explanation: "Under Section 17 of the PWDVA 2005 and Satish Chander Ahuja v. Sneha Ahuja (SC 2020), a wife has an absolute statutory right to reside in the shared household even if the property is owned exclusively by her husband or in-laws.",
            keyLaw: "PWDVA 2005 ss. 17 & 19; Satish Chander Ahuja v. Sneha Ahuja (2021) 1 SCC 414",
            whatToSay: "Under Section 17 of the Domestic Violence Act, I have a legal right to live in the shared household and cannot be evicted without a court order.",
            actionSteps: [
              "Call Women Helpline 181 or 112 if locked out of the matrimonial home.",
              "Contact the District Protection Officer or One Stop Centre (Sakhi) to file a Domestic Incident Report (DIR).",
              "Seek a Residence Order under PWDVA s. 19 from the Judicial Magistrate."
            ],
            doNot: "Do not leave behind your identity proofs, children's documents, or jewellery records if forced out.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (issue === "stridhan") {
          return makeVerdict("illegal", {
            headline: "No - your jewellery, gifts, and stridhan belong solely to you; keeping them is criminal breach of trust.",
            explanation: "The Supreme Court (Pratibha Rani; Maya Gopinathan v. Anoop S.B. 2024) has repeatedly held that stridhan is a woman's absolute property and her husband/in-laws hold it only as trustees. Refusing to return it attracts BNS s. 316 and recovery orders under PWDVA s. 19(8).",
            keyLaw: "PWDVA 2005 s. 19(8); BNS 2023 s. 316 (old IPC 406); Maya Gopinathan v. Anoop S.B. (SC 2024)",
            whatToSay: "My stridhan and wedding jewellery are my sole legal property. Please return them immediately.",
            actionSteps: [
              "Make a written list of all jewellery/gifts with wedding photos, bills, or witness details.",
              "Request recovery of stridhan under PWDVA s. 19(8) before the Magistrate or file a complaint under BNS s. 316.",
              "Seek free legal assistance via NALSA (15100) or Women Helpline (181)."
            ],
            doNot: "Do not sign any paper claiming you have already taken back all your stridhan if you have not.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("illegal", {
          headline: "No - physical, verbal, emotional, and economic abuse are all illegal under the Domestic Violence Act.",
          explanation: "PWDVA 2005 s. 3 covers not just physical hitting, but also verbal/emotional humiliation and economic abuse (denying household funds or stopping you from working). You can seek protection, residence, maintenance, and compensation orders quickly from a Magistrate.",
          keyLaw: "PWDVA 2005 ss. 3, 18, 19, 20 & 22; BNS 2023 s. 85",
          whatToSay: "I will not tolerate abuse; I am contacting Women Helpline 181 and a Protection Officer to enforce my legal rights.",
          actionSteps: [
            "Keep a safe log of incidents, messages, medical bills, and audio/photo evidence.",
            "Reach out to Women Helpline 181, a One Stop Centre (Sakhi), or NALSA Free Legal Aid (15100).",
            "File a Domestic Incident Report (DIR) for Magistrate orders on protection and monthly maintenance."
          ],
          doNot: "Do not delete threatening messages or hide medical records of injuries.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 21. False 498A / BNS s. 85 Safeguards */
    {
      id: "false_498a",
      title: "False 498A / BNS Section 85 Complaint Safeguards",
      triggers: [
        "498a", "false 498a", "fake 498a", "bns 85", "section 85",
        "wife filed false", "false dowry", "anticipatory bail 498a",
        "caw cell", "dowry case false"
      ],
      linkedRuleIds: ["pol_18", "pol_03", "pol_08"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["nalsa", "police"]),
      questions: [
        {
          id: "fir",
          prompt: "Has an FIR already been registered against you or your family?",
          options: [
            { value: "no", label: "No, only threat / CAW notice" },
            { value: "yes", label: "Yes, FIR registered" }
          ]
        },
        {
          id: "notice",
          prompt: "Did police serve a written BNSS s. 35(3) appearance notice?",
          options: [
            { value: "no", label: "No notice / threatening arrest" },
            { value: "yes", label: "Yes, written notice served" }
          ]
        }
      ],
      evaluate: function (answers) {
        var fir = answers.fir || "no";
        var notice = answers.notice || "no";
        var hl = pickHelplines(["nalsa", "police"]);

        if (fir === "yes" && notice === "no") {
          return makeVerdict("illegal", {
            headline: "No - police CANNOT automatically arrest you or your family in a BNS s. 85 (old 498A) case without a BNSS s. 35(3) notice.",
            explanation: "Because BNS s. 85 (old IPC 498A) carries a maximum sentence of 3 years (under 7 years), the Supreme Court's binding Arnesh Kumar (2014) and Satender Kumar Antil (2022) rulings strictly forbid automatic arrest. Police must serve a written BNSS s. 35(3) notice and record specific necessity reasons.",
            keyLaw: "BNSS 2023 ss. 35(3), 482 & 528; BNS s. 85 (old IPC 498A); Arnesh Kumar v. State of Bihar (2014) 8 SCC 273",
            whatToSay: "Under Arnesh Kumar and BNSS Section 35(3), automatic arrest is barred for offences up to 7 years. Please serve a written notice; I will fully cooperate.",
            actionSteps: [
              "Apply immediately for Anticipatory Bail under BNSS s. 482 before the Sessions Court or High Court.",
              "Preserve all WhatsApp chats, call logs, bank transfers, and location/travel proofs showing innocence.",
              "If allegations against distant or elderly relatives are vague, consult your lawyer on High Court FIR quashing under BNSS s. 528."
            ],
            doNot: "Do not abscond, threaten the complainant, or pay bribes to police to 'close' the FIR.",
            rtiSuggested: false,
            bribeSuggested: true,
            helplines: hl
          });
        }

        if (fir === "no") {
          return makeVerdict("conditional", {
            headline: "Police cannot arrest you on a mere threat or pre-FIR mediation notice - prepare evidence and cooperate calmly.",
            explanation: "Before an FIR is registered, CAW Cell / mediation notices are meant for counselling and settlement, not arrest. Even if an FIR is later filed under BNS s. 85, the Arnesh Kumar safeguard bars automatic arrest without a BNSS s. 35(3) notice.",
            keyLaw: "BNSS 2023 ss. 35(3) & 482; Arnesh Kumar v. State of Bihar (2014) 8 SCC 273",
            whatToSay: "I am ready to cooperate with lawful mediation and place my written facts and documents on record.",
            actionSteps: [
              "Back up all chats, emails, financial records, and gift lists in a secure folder.",
              "Attend CAW/mediation sessions calmly with written facts after consulting a lawyer.",
              "If an FIR is likely, keep an Anticipatory Bail petition (BNSS s. 482) ready."
            ],
            doNot: "Do not send angry or threatening messages to your spouse or in-laws, as they will be used as evidence.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Comply with the written BNSS s. 35(3) notice and seek Anticipatory Bail / quashing through your lawyer.",
          explanation: "As long as you appear and cooperate with a written BNSS s. 35(3) notice, police cannot arrest you without recorded statutory necessity. You can place exculpatory evidence on record and ask the High Court to quash a malicious FIR under BNSS s. 528.",
          keyLaw: "BNSS 2023 ss. 35(5), 482 & 528; Satender Kumar Antil v. CBI (2022)",
          whatToSay: "I am appearing in compliance with your written BNSS Section 35(3) notice and submitting my documentary evidence.",
          actionSteps: [
            "Appear on the notice date with your lawyer's guidance and take written acknowledgement of attendance.",
            "File for Anticipatory Bail (BNSS s. 482) or regular bail as advised by counsel.",
            "Keep copies of all documents submitted to the Investigating Officer."
          ],
          doNot: "Do not skip notice dates or sign statements without reading every line.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 22. Blackmail / Sextortion / Stalking */
    {
      id: "blackmail_stalking",
      title: "Blackmail, Sextortion, Stalking, or Online Harassment",
      triggers: [
        "blackmail", "blackmailing", "sextortion", "private photos", "leaking photos",
        "morphed photos", "stalking", "stalker", "cyber stalking", "online harassment",
        "loan app blackmail", "ex threatening", "nude photos"
      ],
      linkedRuleIds: ["pol_20", "pol_19"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["cyber", "women", "police"]),
      questions: [
        {
          id: "type",
          prompt: "What is the person doing?",
          options: [
            { value: "sextortion", label: "Threatening to leak photos/videos" },
            { value: "stalking", label: "Stalking / fake IDs / online harassment" }
          ]
        },
        {
          id: "paid",
          prompt: "Are they demanding money or favours?",
          options: [
            { value: "yes", label: "Yes, demanding money / favours" },
            { value: "no", label: "No money demand, harassing me" }
          ]
        }
      ],
      evaluate: function (answers) {
        var type = answers.type || "sextortion";
        var hl = pickHelplines(["cyber", "women", "police"]);

        if (type === "sextortion") {
          return makeVerdict("illegal", {
            headline: "No - blackmailing or threatening to leak private/morphed photos is a serious non-bailable crime. NEVER pay.",
            explanation: "Sextortion and photo blackmail are punishable with strict imprisonment under BNS s. 308 (extortion), BNS s. 77 (voyeurism), and IT Act ss. 66E & 67/67A. Cybercrime police handle such complaints confidentially and can order platforms to take down intimate imagery.",
            keyLaw: "BNS 2023 ss. 308, 77 & 351; Information Technology Act 2000 ss. 66E, 67 & 67A; IT Rules 2021 Rule 3(2)(b)",
            whatToSay: "I am not paying anything and have reported your number and messages to Cybercrime 1930 and police.",
            actionSteps: [
              "Take full screenshots showing phone numbers, profile URLs, chat threats, and payment IDs before blocking.",
              "Report immediately on cybercrime.gov.in and call 1930 (National Cybercrime Helpline).",
              "Use StopNCII.org (free hash-based prevention) and platform takedown forms (mandatory 24-hour removal under IT Rules 2021)."
            ],
            doNot: "Do NOT pay a single rupee to a blackmailer - paying almost always leads to repeated demands.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("illegal", {
          headline: "No - physical stalking, cyber stalking, fake profiles, or persistent online harassment is a punishable crime.",
          explanation: "Under BNS s. 78 (old IPC 354D), following someone or monitoring their online activity despite clear disinterest is criminal stalking, and impersonation/fake profiles violate IT Act ss. 66C & 66D. You can file a Zero FIR at any police station or report online.",
          keyLaw: "BNS 2023 ss. 78 & 79 (old IPC 354D & 509); Information Technology Act 2000 ss. 66C & 66D",
          whatToSay: "Stop contacting or following me immediately. Any further contact will be added to my police and cybercrime complaint.",
          actionSteps: [
            "Send one clear written message saying 'Do not contact me again', then stop engaging and save all evidence.",
            "Report online harassment on cybercrime.gov.in (1930) or call Women Helpline 181 / 112 for physical stalking.",
            "File a Zero FIR at the nearest police station under BNS s. 78."
          ],
          doNot: "Do not delete threatening chats, call logs, or fake profile URLs before saving screenshots.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 23. Adult Marriage Without Parents' Permission */
    {
      id: "adult_marriage",
      title: "Adult Marriage Without Parents' Permission",
      triggers: [
        "adult marriage", "parents permission", "marry without parents",
        "love marriage", "intercaste marriage", "interfaith marriage",
        "court marriage", "special marriage", "police protection marriage",
        "eloping", "marry against parents"
      ],
      linkedRuleIds: ["cons_12"],
      defaultShard: "constitution",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "women", "nalsa"]),
      questions: [
        {
          id: "age",
          prompt: "Are both partners legal adults (woman 18+ and man 21+) consenting freely?",
          options: [
            { value: "yes", label: "Yes, both legal age & consenting" },
            { value: "no", label: "One partner is under legal age" }
          ]
        },
        {
          id: "threat",
          prompt: "Are family members or police threatening violence or false kidnapping cases?",
          options: [
            { value: "yes", label: "Yes, threats or police pressure" },
            { value: "no", label: "No active threats" }
          ]
        }
      ],
      evaluate: function (answers) {
        var age = answers.age || "yes";
        var threat = answers.threat || "no";
        var hl = pickHelplines(["police", "women", "nalsa"]);

        if (age === "no") {
          return makeVerdict("illegal", {
            headline: "No - marriage below the legal age (18 for women, 21 for men) is illegal under Indian law.",
            explanation: "Under the Prohibition of Child Marriage Act 2006, solemnizing or participating in a marriage where the bride is under 18 or the groom is under 21 is a punishable offence. Wait until both partners reach the statutory age.",
            keyLaw: "Prohibition of Child Marriage Act 2006 ss. 2, 9 & 10",
            whatToSay: "We will wait until both of us legally meet the statutory age of marriage.",
            actionSteps: [
              "Wait until both partners complete the legal minimum age (18 for woman, 21 for man).",
              "If facing forced underage marriage by family, call 112 or 181 immediately."
            ],
            doNot: "Do not forge age documents or attempt an underage marriage.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (threat === "yes") {
          return makeVerdict("legal", {
            headline: "Yes - consenting adults have a fundamental right to marry without parents' permission, and can get Police Protection.",
            explanation: "The Supreme Court (Lata Singh 2006; Shafin Jahan 2018; Shakti Vahini 2018) has affirmed that an adult's choice of life partner is protected under Article 21. Neither parents, caste panchayats, nor police can harass or separate a consenting adult couple.",
            keyLaw: "Constitution of India Art. 21; Special Marriage Act 1954; Lata Singh v. State of UP (2006); Shakti Vahini v. UOI (2018)",
            whatToSay: "We are both consenting legal adults married of our own free will. Under Article 21 and the Supreme Court's Lata Singh ruling, we request police protection and no interference.",
            actionSteps: [
              "Send a signed intimation letter with age proofs and marriage certificate to the local SP/DCP and SHO by email/Registered Post so a false kidnapping FIR cannot stand.",
              "If facing active threats, file a quick Protection Petition before the High Court or approach the District SP Safe House (mandated by Shakti Vahini).",
              "Call 112 or 181 immediately if confronted or threatened."
            ],
            doNot: "Do not go alone to a hostile family meeting without police/legal safeguard if threats have been made.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("legal", {
          headline: "Yes - two consenting adults (woman 18+, man 21+) can legally marry without parents' permission.",
          explanation: "Under Article 21 of the Constitution, the Special Marriage Act 1954, and personal marriage laws, parental consent is not a legal requirement once both partners are of legal age and consent freely.",
          keyLaw: "Constitution of India Art. 21; Special Marriage Act 1954; Shafin Jahan v. Asokan K.M. (2018) 16 SCC 368",
          whatToSay: "We are both consenting adults exercising our constitutional right to marry under Indian law.",
          actionSteps: [
            "Keep original age proofs (10th certificate/Passport/Aadhaar) and address proofs ready.",
            "Register the marriage officially under the Special Marriage Act 1954 or applicable personal law.",
            "Keep certified copies of your marriage registration certificate safely."
          ],
          doNot: "Do not rely on unregistered notary affidavits - notary papers are NOT a valid marriage certificate.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 24. Noise Pollution Past 10 PM */
    {
      id: "noise_pollution",
      title: "Loud Music or Loudspeakers Past 10 PM",
      triggers: [
        "noise pollution", "loudspeaker", "loud music", "10 pm", "10pm",
        "dj night", "neighbour music", "neighbor music", "dj past 10",
        "loud noise", "construction night"
      ],
      linkedRuleIds: ["pol_11"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police"]),
      questions: [
        {
          id: "time",
          prompt: "Is the loud music or loudspeaker playing between 10 PM and 6 AM?",
          options: [
            { value: "night", label: "Yes, 10 PM to 6 AM" },
            { value: "day", label: "No, daytime (6 AM - 10 PM)" }
          ]
        },
        {
          id: "permission",
          prompt: "Where is the sound coming from?",
          options: [
            { value: "outdoors", label: "Outdoors / residential / near hospital" },
            { value: "closed", label: "Closed auditorium / permitted festival" }
          ]
        }
      ],
      evaluate: function (answers) {
        var time = answers.time || "night";
        var permission = answers.permission || "outdoors";
        var hl = pickHelplines(["police"]);

        if (time === "night" && permission === "outdoors") {
          return makeVerdict("illegal", {
            headline: "No - playing loudspeakers or DJ music outdoors between 10 PM and 6 AM is strictly illegal.",
            explanation: "Under Rule 5(2) of the Noise Pollution (Regulation and Control) Rules 2000 and the Supreme Court's Noise Pollution judgment (2005), outdoor loudspeakers and public address systems are completely banned from 10 PM to 6 AM. Police are legally required to stop the noise and seize equipment if ignored.",
            keyLaw: "Noise Pollution (Regulation and Control) Rules 2000 Rule 5(2); In Re: Noise Pollution (2005) 5 SCC 733; BNS s. 270 (public nuisance)",
            whatToSay: "Under Rule 5(2) of the Noise Pollution Rules 2000, outdoor loudspeakers are banned past 10 PM. Please send a PCR van immediately and keep my caller identity confidential.",
            actionSteps: [
              "Call 112 and log a formal complaint number (ask the control room not to share your phone number with the offender).",
              "Record a short video from your window showing the time and noise level.",
              "If police fail to act, escalate to the DCP/SP control room or State Pollution Control Board portal."
            ],
            doNot: "Do not confront an intoxicated crowd alone at night; let 112 PCR handle it.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (time === "night" && permission === "closed") {
          return makeVerdict("conditional", {
            headline: "Limited exceptions exist only for soundproof closed halls or up to 15 notified festival nights until midnight.",
            explanation: "Under Rule 5(2)-(3), closed premises (auditoriums/banquet halls) or up to 15 state-notified festival nights per year (extended only up to 12 midnight) have limited exemptions, but sound leaking into residential neighbourhoods above 45 dB at night is still unlawful.",
            keyLaw: "Noise Pollution (Regulation and Control) Rules 2000 Rule 5(2)-(3) & Schedule",
            whatToSay: "Even with a festival or hall event, sound cannot disturb residential homes past statutory decibel limits; please lower the volume.",
            actionSteps: [
              "Check if the date is a state-notified festival night (even then, 12 midnight is the hard cap).",
              "If loud sound leaks outdoors past limits or past midnight, call 112."
            ],
            doNot: "Do not assume any festival permits all-night loudspeakers past midnight.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("conditional", {
          headline: "Even in daytime (6 AM - 10 PM), loudspeakers need written permission and must stay within zone decibel limits.",
          explanation: "Rule 5(1) requires written permission from the local authority for public loudspeakers even during the day, and ambient limits apply (55 dB in residential zones, 50 dB in silence zones within 100 metres of hospitals, schools, and courts).",
          keyLaw: "Noise Pollution (Regulation and Control) Rules 2000 Rules 3, 5(1) & 6",
          whatToSay: "Please check whether written loudspeaker permission exists and keep volume within residential/silence-zone limits.",
          actionSteps: [
            "Report excessive daytime noise near hospitals/schools or unpermitted loudspeakers to 112.",
            "File a written complaint with the local Sub-Divisional Magistrate (SDM) under BNSS s. 152 for persistent public nuisance."
          ],
          doNot: "Do not ignore repeated noise violations near hospitals or schools.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 25. Pepper Spray for Self-Defence */
    {
      id: "pepper_spray",
      title: "Carrying and Using Pepper Spray for Self-Defence",
      triggers: [
        "pepper spray", "self defence spray", "self defense spray", "chili spray",
        "carry pepper spray", "pepper spray legal"
      ],
      linkedRuleIds: ["pol_15"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["police", "women"]),
      questions: [
        {
          id: "purpose",
          prompt: "How are you carrying or using the pepper spray?",
          options: [
            { value: "defence", label: "Personal self-defence against attack" },
            { value: "offence", label: "Offensive use / prank / argument" }
          ]
        },
        {
          id: "place",
          prompt: "Where are you carrying it?",
          options: [
            { value: "street", label: "Street / commute / everyday bag" },
            { value: "flight", label: "Airport flight cabin / restricted zone" }
          ]
        }
      ],
      evaluate: function (answers) {
        var purpose = answers.purpose || "defence";
        var place = answers.place || "street";
        var hl = pickHelplines(["police", "women"]);

        if (purpose === "offence") {
          return makeVerdict("illegal", {
            headline: "No - spraying pepper spray offensively, in a verbal argument, or as a prank is a criminal offence.",
            explanation: "Using an irritant spray against someone who is not physically attacking you is voluntarily causing hurt/assault under BNS ss. 115-118 and can lead to arrest and prosecution.",
            keyLaw: "Bharatiya Nyaya Sanhita (BNS) 2023 ss. 115, 118 & 131",
            whatToSay: "Pepper spray is strictly for emergency physical self-defence, never for arguments.",
            actionSteps: [
              "Keep the safety cap locked unless facing an actual physical threat.",
              "Resolve verbal disputes peacefully or walk away and call 112."
            ],
            doNot: "Do not use pepper spray during road rage or verbal disagreements.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        if (place === "flight") {
          return makeVerdict("illegal", {
            headline: "No - pepper spray is prohibited in aircraft cabin baggage and restricted airport security zones.",
            explanation: "While pepper spray is legal to buy and carry on Indian streets, BCAS aviation security rules classify self-defence sprays as restricted dangerous items in flight cabins (and certain high-security checkpoints).",
            keyLaw: "BCAS Aviation Security Prohibited Items List; Aircraft (Security) Rules 2023",
            whatToSay: "I will remove the pepper spray before airport security screening.",
            actionSteps: [
              "Leave pepper spray at home before flying; airlines generally bar it in cabin baggage and restrict it in check-in too.",
              "Check local Metro security notices if travelling through high-security checkpoints."
            ],
            doNot: "Do not carry pepper spray through airport security, as it will be confiscated and may delay your flight.",
            rtiSuggested: false,
            bribeSuggested: false,
            helplines: hl
          });
        }

        return makeVerdict("legal", {
          headline: "Yes - buying, carrying, and using pepper spray for personal self-defence in India is 100% legal.",
          explanation: "Standard personal-defence pepper spray is NOT classified as a restricted firearm/weapon requiring a licence under the Arms Act 1959. Using it proportionately to stop an imminent physical attack is fully protected under the right of private defence (BNS ss. 34-38).",
          keyLaw: "Bharatiya Nyaya Sanhita (BNS) 2023 ss. 34-38; Arms Act 1959 (no licence required for personal pepper spray)",
          whatToSay: "I carry personal pepper spray strictly for lawful self-defence under Indian law.",
          actionSteps: [
            "Buy from a reputable brand and check the expiry date periodically.",
            "If you ever have to use it against an attacker, escape to safety immediately and call 112 / 181 to report the attack."
          ],
          doNot: "Do not spray into the wind or use it once the attacker has backed away.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }
    },

    /* 26. Govt Officer Asking Bribe / Refusing RTI */
    {
      id: "govt_bribe_rti",
      title: "Government Officer Asking Bribe or Refusing RTI",
      triggers: [
        "bribe", "chai pani", "speed money", "passport officer", "rto bribe",
        "municipality", "rti", "file rti", "pio refused", "sub registrar",
        "tehsildar", "patwari", "govt officer bribe", "corruption"
      ],
      linkedRuleIds: ["corr_01", "corr_02", "corr_03", "corr_04", "corr_05", "corr_06", "corr_08", "pass_01", "land_03"],
      defaultShard: "central",
      defaultJuris: "CENTRAL",
      helplines: pickHelplines(["antiCorruption", "passport", "police"]),
      questions: [
        {
          id: "issue",
          prompt: "What is the government official doing?",
          options: [
            { value: "bribe", label: "Demanding bribe / 'chai-pani'" },
            { value: "rti", label: "Refusing RTI or delaying past 30 days" },
            { value: "coerced", label: "I was forced to pay a bribe already" }
          ]
        },
        {
          id: "dept",
          prompt: "Which government department is involved?",
          options: [
            { value: "state", label: "State (RTO / Police / Municipal / Tehsil)" },
            { value: "central", label: "Central (Passport / Tax / PSU / Rail)" }
          ]
        }
      ],
      evaluate: function (answers) {
        var issue = answers.issue || "bribe";
        var dept = answers.dept || "state";
        var hl = pickHelplines(["antiCorruption", "passport", "police"]);

        if (issue === "coerced") {
          return makeVerdict("legal", {
            headline: "Yes - if you were coerced into paying a bribe, you get FULL legal immunity if you report it within 7 days.",
            explanation: "Under the proviso to Section 8(1) of the Prevention of Corruption Act 1988 (amended 2018), a citizen who is forced to give a bribe is NOT punished if they report the matter to law enforcement / ACB / CBI within 7 days from the date of giving the bribe.",
            keyLaw: "Prevention of Corruption Act 1988 s. 8(1) Proviso (7-Day Statutory Immunity); s. 7",
            whatToSay: "I was coerced into paying a bribe and am reporting it within the 7-day statutory immunity window under Section 8(1) of the Prevention of Corruption Act.",
            actionSteps: [
              "Report within 7 days in writing to the State Anti-Corruption Bureau (1064) for state officials or CBI/CVC for central officials.",
              "Attach all details: officer name, office, date, amount, and any call/payment proof.",
              "Keep a stamped copy or online acknowledgement of your report."
            ],
            doNot: "Do not wait past the 7-day statutory reporting window.",
            rtiSuggested: true,
            bribeSuggested: true,
            helplines: hl
          });
        }

        if (issue === "rti") {
          return makeVerdict("illegal", {
            headline: "No - a PIO cannot refuse your RTI, ask 'why' you want the info, or delay past 30 days.",
            explanation: "Under RTI Act 2005 ss. 6(2) and 7(1), you never have to give a reason for seeking information, and the PIO must reply within 30 days (48 hours for life and liberty). Refusal or delay attracts a personal penalty of Rs. 250/day (up to Rs. 25,000) on the PIO under s. 20.",
            keyLaw: "Right to Information (RTI) Act 2005 ss. 6(2), 7(1), 19(1) & 20",
            whatToSay: "Under RTI Act Section 6(2), I am not required to state a reason, and under Section 7(1) a reply is mandatory within 30 days. Please give me a stamped receipt.",
            actionSteps: [
              "File online on rtionline.gov.in (Central) or your State RTI portal for Rs. 10 so nobody can refuse paper acceptance.",
              "If refused offline, send the RTI application by Speed Post with an Rs. 10 Indian Postal Order (IPO).",
              "If no reply comes in 30 days or if wrongly rejected, file a free First Appeal under Section 19(1) within 30 days."
            ],
            doNot: "Do not pay extra copying fees if the PIO missed the 30-day deadline - information must be given FREE under s. 7(6).",
            rtiSuggested: true,
            bribeSuggested: false,
            helplines: hl
          });
        }

        var agency =
          dept === "central"
            ? "CBI Anti-Corruption Branch, CVC (portal.cvc.gov.in), or CPGRAMS (pgportal.gov.in)"
            : "State Anti-Corruption Bureau (ACB helpline 1064) or State Lokayukta";

        return makeVerdict("illegal", {
          headline: "No - demanding a bribe or 'speed money' for any government service is a crime punishable with 3 to 7 years jail.",
          explanation: "Under Section 7 of the Prevention of Corruption Act 1988, any public servant who demands or accepts undue advantage for doing (or delaying) an official duty commits a cognizable criminal offence. Filing a targeted RTI asking for daily file-movement status also breaks bureaucratic stalling legally.",
          keyLaw: "Prevention of Corruption Act 1988 s. 7; RTI Act 2005 s. 6; Citizen Charter / Right to Public Services Acts",
          whatToSay: "I have submitted all required documents as per the official checklist. Please give me any objection in writing or issue my application receipt.",
          actionSteps: [
            "Do NOT pay the bribe; ask for any stated deficiency strictly in writing.",
            "Report the demand to " + agency + " (helpline 1064).",
            "File a Rs. 10 RTI asking for the daily progress report of your application and name/designation of the officer holding the file."
          ],
          doNot: "Do not pay cash through touts or agents without official government portal receipts.",
          rtiSuggested: true,
          bribeSuggested: true,
          helplines: hl
        });
      }
    }
  ];

  /* Universal Context Advisor for any question outside the 26 scenarios */
  var UNIVERSAL_SCENARIO = {
    id: "universal_context",
    title: "General Indian Law Check",
    triggers: [],
    linkedRuleIds: [],
    defaultShard: "central",
    defaultJuris: "CENTRAL",
    helplines: pickHelplines(["police", "consumer", "nalsa"]),
    questions: [
      {
        id: "who",
        prompt: "Who is doing this?",
        options: [
          { value: "police", label: "Police / Traffic" },
          { value: "govt", label: "Govt Officer / Office" },
          { value: "private", label: "Company / Bank / Hospital / College" },
          { value: "person", label: "Landlord / Neighbour / Individual" }
        ]
      },
      {
        id: "written",
        prompt: "Did they show a written legal order or official notice?",
        options: [
          { value: "no", label: "Verbal only" },
          { value: "yes", label: "Yes, written order" }
        ]
      },
      {
        id: "money",
        prompt: "Are they demanding cash/bribe or withholding your money/documents?",
        options: [
          { value: "no", label: "No" },
          { value: "yes", label: "Yes" }
        ]
      }
    ],
    evaluate: function (answers, context) {
      var who = (answers && answers.who) || "govt";
      var written = (answers && answers.written) || "no";
      var money = (answers && answers.money) || "no";
      var ctx = context || {};
      var rules = Array.isArray(ctx.matchedRules) ? ctx.matchedRules : [];
      var statutes = Array.isArray(ctx.matchedStatutes) ? ctx.matchedStatutes : [];
      var topRule = rules.length > 0 ? rules[0] : null;
      var topStat = statutes.length > 0 ? statutes[0] : null;

      var topCitation = "";
      if (topRule) {
        topCitation = stripInternalIds(topRule.law_citation || topRule.citation || "");
      }
      if (!topCitation && topStat) {
        var actName = stripInternalIds(topStat.act || topStat.title || "");
        var secName = stripInternalIds(topStat.section || topStat.sec || "");
        topCitation = actName && secName ? actName + ", " + secName : (actName || secName);
      }

      var hlKeys = ["nalsa"];
      if (who === "police") hlKeys = ["police", "antiCorruption", "nalsa"];
      else if (who === "govt") hlKeys = ["antiCorruption", "police", "nalsa"];
      else if (who === "private") hlKeys = ["consumer", "rbi", "nalsa"];
      else hlKeys = ["police", "consumer", "nalsa"];
      var hl = pickHelplines(hlKeys);

      if ((who === "police" || who === "govt") && money === "yes" && written === "no") {
        return makeVerdict("illegal", {
          headline: "No - a public official cannot verbally demand cash or hold your documents without a written legal order and official receipt.",
          explanation: "Any unreceipted cash demand by a police or government official violates Section 7 of the Prevention of Corruption Act 1988, and arbitrary verbal seizures violate Article 21 due process." +
            (topRule && topRule.claim ? " Matched rule context: " + cleanText(topRule.claim) + "." : ""),
          keyLaw: topCitation || "Prevention of Corruption Act 1988 s. 7; Constitution of India Art. 21; RTI Act 2005 s. 6",
          whatToSay: (topRule && (topRule.what_to_say || topRule.whatToSay)) ||
            "Please put this demand or objection in writing with the exact legal section and issue an official receipt.",
          actionSteps: [
            "Refuse any unreceipted cash payment and ask for the order in writing.",
            "Note the official's name, designation, office, and time of the incident.",
            "Report bribery to Anti-Corruption Helpline 1064 (or CBI/CVC for central offices) and file a Rs. 10 RTI for official status."
          ],
          doNot: (topRule && (topRule.do_not || topRule.doNot)) ||
            "Do not hand over cash or original documents without an official stamped receipt.",
          rtiSuggested: true,
          bribeSuggested: true,
          helplines: hl
        });
      }

      if (who === "private" && money === "yes") {
        return makeVerdict("illegal", {
          headline: "No - a private company, bank, hospital, or college cannot unlawfully withhold your money or original documents.",
          explanation: "Private entities are bound by the Consumer Protection Act 2019, Indian Contract Act 1872, and sector regulators (RBI/UGC/IRDAI/RERA). Unilateral penalties or retaining original certificates without statutory backing are unenforceable." +
            (topRule && topRule.claim ? " Relevant rule: " + cleanText(topRule.claim) + "." : ""),
          keyLaw: topCitation || "Consumer Protection Act 2019 s. 2(47); Indian Contract Act 1872 ss. 73-74",
          whatToSay: (topRule && (topRule.what_to_say || topRule.whatToSay)) ||
            "Please provide the exact written contract clause or statutory rule for this charge and return my dues/documents promptly.",
          actionSteps: [
            "Send a concise written email to the organization's Grievance Officer attaching your bills/receipts.",
            "File a free complaint on National Consumer Helpline (1915) or the relevant regulator (RBI CMS 14448 / UGC / RERA).",
            "If unresolved, file an online consumer case on E-Daakhil (edaakhil.nic.in)."
          ],
          doNot: (topRule && (topRule.do_not || topRule.doNot)) ||
            "Do not pay disputed amounts in cash without an itemized invoice.",
          rtiSuggested: false,
          bribeSuggested: false,
          helplines: hl
        });
      }

      var inferredType = "conditional";
      if (topRule) {
        var rv = String(topRule.verdict || "").toLowerCase();
        if (rv === "illegal" && written === "no") inferredType = "illegal";
        else if (rv === "citizen_right" || rv === "legal_right" || rv === "right") inferredType = "legal";
      }

      var baseHeadline =
        written === "no"
          ? "Insist on a written legal order or statutory basis before complying with a verbal demand."
          : "Verify the exact Act, section number, and authority on the written order before taking your next step.";

      if (inferredType === "illegal" && topRule && topRule.claim) {
        baseHeadline = "Likely not allowed based on matched Indian law: " + cleanText(topRule.claim);
      } else if (inferredType === "legal" && topRule && topRule.claim) {
        baseHeadline = "Your legal right is protected here: " + cleanText(topRule.claim);
      }

      var expParts = [];
      if (who === "police") {
        expParts.push("Police actions must strictly follow written procedures under the Bharatiya Nagarik Suraksha Sanhita (BNSS) 2023 and Constitution Articles 21 and 22.");
      } else if (who === "govt") {
        expParts.push("Government authorities must act through reasoned written orders; you can use the RTI Act 2005 to compel official transparency.");
      } else if (who === "private") {
        expParts.push("Private service providers must follow fair contract terms, sector regulator rules, and the Consumer Protection Act 2019.");
      } else {
        expParts.push("Private disputes between individuals are governed by civil contract/property law and criminal safeguards under BNS 2023 if threats or trespass occur.");
      }
      if (topCitation) {
        expParts.push("Top matched Indian legal provision: " + topCitation + ".");
      }

      return makeVerdict(inferredType, {
        headline: baseHeadline,
        explanation: expParts.join(" "),
        keyLaw: topCitation || "Constitution of India Art. 14 & Art. 21; Relevant Central/State Statute",
        whatToSay: (topRule && (topRule.what_to_say || topRule.whatToSay)) ||
          "Please share the exact written rule, notice, or legal authority for this action so I can verify it.",
        actionSteps: [
          "Ask for everything in writing (notice, receipt, email, or reference number) and preserve all evidence.",
          who === "govt" || who === "police"
            ? "File a Rs. 10 RTI or escalate to the senior officer (SP/DCP/Nodal Officer) if proper written procedure is skipped."
            : "Send a clear written notice and escalate via Consumer Helpline (1915), police (112 for threats), or NALSA legal aid (15100).",
          "Review the exact verified statutory sections listed below before responding formally."
        ],
        doNot: (topRule && (topRule.do_not || topRule.doNot)) ||
          "Do not sign blank papers or comply with undocumented verbal threats.",
        rtiSuggested: who === "govt" || who === "police",
        bribeSuggested: (who === "govt" || who === "police") && money === "yes",
        helplines: hl
      });
    }
  };

  function getScenarioById(id) {
    if (!id) return null;
    if (id === UNIVERSAL_SCENARIO.id) return UNIVERSAL_SCENARIO;
    for (var i = 0; i < SCENARIOS.length; i++) {
      if (SCENARIOS[i].id === id) return SCENARIOS[i];
    }
    return null;
  }

  function detectScenario(query, matchedRules) {
    var norm = normalizeQuery(query);
    var rules = Array.isArray(matchedRules) ? matchedRules : [];
    var ruleIdSet = Object.create(null);
    for (var r = 0; r < rules.length && r < 5; r++) {
      if (rules[r] && rules[r].id) {
        ruleIdSet[String(rules[r].id)] = 5 - r;
      }
    }

    var bestScenario = null;
    var bestScore = 0;

    for (var i = 0; i < SCENARIOS.length; i++) {
      var sc = SCENARIOS[i];
      var score = 0;

      if (norm) {
        for (var t = 0; t < sc.triggers.length; t++) {
          var trig = sc.triggers[t];
          if (trig.indexOf(" ") !== -1) {
            if (norm.indexOf(trig) !== -1) {
              score += 20 + trig.length;
            } else {
              var parts = trig.split(" ");
              var allPresent = true;
              for (var p = 0; p < parts.length; p++) {
                if (!hasWord(norm, parts[p])) {
                  allPresent = false;
                  break;
                }
              }
              if (allPresent) {
                score += 14 + trig.length;
              }
            }
          } else if (hasWord(norm, trig)) {
            score += 12 + trig.length;
          }
        }
      }

      if (sc.linkedRuleIds && sc.linkedRuleIds.length > 0) {
        for (var l = 0; l < sc.linkedRuleIds.length; l++) {
          var weight = ruleIdSet[sc.linkedRuleIds[l]];
          if (weight) {
            score += norm ? weight * 4 : weight * 8;
          }
        }
      }

      if (score > bestScore) {
        bestScore = score;
        bestScenario = sc;
      }
    }

    if (bestScenario && bestScore >= 12) {
      return bestScenario;
    }
    return UNIVERSAL_SCENARIO;
  }

  function formatContextSummary(scenario, answers) {
    if (!scenario || !Array.isArray(scenario.questions) || !answers || typeof answers !== "object") {
      return "";
    }
    var parts = [];
    for (var i = 0; i < scenario.questions.length; i++) {
      var q = scenario.questions[i];
      var val = answers[q.id];
      if (val == null || val === "") continue;
      var label = String(val);
      for (var o = 0; o < q.options.length; o++) {
        if (q.options[o].value === val) {
          label = q.options[o].label;
          break;
        }
      }
      parts.push(label);
    }
    if (answers._state) {
      parts.push("State: " + cleanText(answers._state));
    }
    return parts.join("; ");
  }

  function evaluateAdvisor(query, answers, matchedRules, matchedStatutes) {
    var ans = answers && typeof answers === "object" ? answers : {};
    var scenario =
      (ans._scenarioId && getScenarioById(ans._scenarioId)) ||
      detectScenario(query, matchedRules);

    var context = {
      query: cleanText(query || ""),
      matchedRules: Array.isArray(matchedRules) ? matchedRules : [],
      matchedStatutes: Array.isArray(matchedStatutes) ? matchedStatutes : [],
      state: cleanText(ans._state || "")
    };

    var result = scenario.evaluate(ans, context);
    result.scenarioId = scenario.id;
    result.scenarioTitle = scenario.title;
    result.isUniversal = scenario.id === UNIVERSAL_SCENARIO.id;
    result.linkedRuleIds = Array.isArray(scenario.linkedRuleIds) ? scenario.linkedRuleIds.slice() : [];
    result.defaultShard = scenario.defaultShard || "central";
    result.defaultJuris = scenario.defaultJuris || "CENTRAL";
    result.contextSummary = formatContextSummary(scenario, ans);
    return result;
  }

  return {
    VERDICT_LABELS: VERDICT_LABELS,
    HELPLINES: HELPLINES,
    HERO_EXAMPLES: HERO_EXAMPLES,
    SCENARIOS: SCENARIOS,
    UNIVERSAL_SCENARIO: UNIVERSAL_SCENARIO,
    getScenarioById: getScenarioById,
    detectScenario: detectScenario,
    formatContextSummary: formatContextSummary,
    evaluateAdvisor: evaluateAdvisor
  };
});
