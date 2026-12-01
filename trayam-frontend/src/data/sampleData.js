/**
 * Temporary sample data for the frontend demo.
 * Replace with live data from the existing database later via src/api/dataService.js.
 * This is NOT live or verified hospital information.
 */

export const emergencyTypes = [
  {
    id: "heart",
    title: "Heart or breathing problem",
    icon: "heart",
    facilities: ["Emergency care", "ICU", "Cardiac care"],
    requiredFacility: "Cardiac care",
  },
  {
    id: "stroke",
    title: "Stroke or unconsciousness",
    icon: "brain",
    facilities: ["Emergency care", "ICU", "Stroke unit"],
    requiredFacility: "Stroke unit",
  },
  {
    id: "accident",
    title: "Accident or injury",
    icon: "ambulance",
    facilities: ["Emergency care", "Trauma centre", "ICU"],
    requiredFacility: "Trauma centre",
  },
  {
    id: "burns",
    title: "Burns, poisoning or bites",
    icon: "flame",
    facilities: ["Emergency care", "Burns unit", "ICU"],
    requiredFacility: "Burns unit",
  },
  {
    id: "pregnancy",
    title: "Pregnancy or childbirth",
    icon: "baby",
    facilities: ["Emergency care", "Maternity", "NICU"],
    requiredFacility: "Maternity",
  },
  {
    id: "illness",
    title: "Severe pain or sudden illness",
    icon: "stethoscope",
    facilities: ["Emergency care", "ICU"],
    requiredFacility: "Emergency care",
  },
  {
    id: "unsure",
    title: "I am not sure",
    icon: "help",
    facilities: [],
    requiredFacility: null,
  },
];

export const suggestedLocations = [
  {
    id: "indiranagar",
    name: "Indiranagar, Bengaluru",
    state: "Karnataka",
    lat: 12.9784,
    lng: 77.6408,
  },
  {
    id: "mgroad",
    name: "MG Road, Bengaluru",
    state: "Karnataka",
    lat: 12.975,
    lng: 77.6063,
  },
  {
    id: "koramangala",
    name: "Koramangala, Bengaluru",
    state: "Karnataka",
    lat: 12.9352,
    lng: 77.6245,
  },
];

export const insurers = [
  { id: "star", name: "Star Health" },
  { id: "hdfc", name: "HDFC ERGO" },
  { id: "icici", name: "ICICI Lombard" },
  { id: "niva", name: "Niva Bupa" },
  { id: "ayushman", name: "Ayushman Bharat" },
];

export const hospitals = [
  {
    id: "aarogya",
    name: "Aarogya Family Hospital",
    area: "Indiranagar",
    city: "Bengaluru",
    state: "Karnataka",
    address: "24, 100 Feet Road, Indiranagar, Bengaluru, Karnataka 560038",
    lat: 12.9781,
    lng: 77.6412,
    phone: "+918012345670",
    openNow: true,
    facilities: ["Emergency care", "ICU", "Cardiac care", "Trauma centre"],
    insurers: ["star", "hdfc", "ayushman"],
    has24x7: true,
  },
  {
    id: "sahaya",
    name: "Sahaya Medical Centre",
    area: "Indiranagar",
    city: "Bengaluru",
    state: "Karnataka",
    address: "12, Dual Garden Road, Indiranagar, Bengaluru, Karnataka 560038",
    lat: 12.9795,
    lng: 77.643,
    phone: "+918012345671",
    openNow: true,
    facilities: ["Emergency care", "ICU", "Cardiac care", "Stroke unit"],
    insurers: ["hdfc", "icici"],
    has24x7: true,
  },
  {
    id: "careplus",
    name: "CarePlus Emergency Hospital",
    area: "Domlur",
    city: "Bengaluru",
    state: "Karnataka",
    address: "88, Inner Ring Road, Domlur, Bengaluru, Karnataka 560071",
    lat: 12.9608,
    lng: 77.6387,
    phone: "+918012345672",
    openNow: true,
    facilities: ["Emergency care", "ICU", "Burns unit", "Trauma centre"],
    insurers: ["star", "niva"],
    has24x7: true,
  },
  {
    id: "mothercare",
    name: "MotherCare Maternity Hospital",
    area: "HAL 2nd Stage",
    city: "Bengaluru",
    state: "Karnataka",
    address: "45, 100 Feet Road, HAL 2nd Stage, Bengaluru, Karnataka 560008",
    lat: 12.9701,
    lng: 77.6472,
    phone: "+918012345673",
    openNow: true,
    facilities: ["Emergency care", "Maternity", "NICU", "ICU"],
    insurers: ["star", "hdfc", "ayushman"],
    has24x7: true,
  },
];

export const firstAidTopics = [
  {
    id: "bleeding",
    title: "Bleeding and injuries",
    detailTitle: "Severe bleeding",
    icon: "bandage",
    warning: "Call 112 or 108 if bleeding is heavy or does not stop.",
    steps: [
      { icon: "hand", text: "Apply firm pressure with a clean cloth" },
      { icon: "person", text: "Keep the person still" },
      { icon: "shield-alert", text: "Do not remove deeply embedded objects" },
      { icon: "ambulance", text: "Seek emergency help" },
    ],
  },
  {
    id: "burns",
    title: "Burns",
    detailTitle: "Burns",
    icon: "flame",
    warning: "Call 112 or 108 for large burns, face burns, or if the person is in shock.",
    steps: [
      { icon: "droplets", text: "Cool the burn under clean running water for 20 minutes" },
      { icon: "watch", text: "Remove rings or tight items before swelling starts" },
      { icon: "layers", text: "Cover loosely with cling film or a clean cloth" },
      { icon: "ambulance", text: "Seek emergency help for serious burns" },
    ],
  },
  {
    id: "breathing",
    title: "Breathing problems",
    detailTitle: "Breathing problems",
    icon: "wind",
    warning: "Call 112 or 108 if the person cannot speak, is turning blue, or collapses.",
    steps: [
      { icon: "person", text: "Help the person sit upright and loosen tight clothing" },
      { icon: "wind", text: "Encourage slow, calm breaths if they can breathe" },
      { icon: "pill", text: "Help them use their own prescribed inhaler if they have one" },
      { icon: "ambulance", text: "Call emergency services if breathing does not improve" },
    ],
  },
  {
    id: "poison",
    title: "Poisoning and bites",
    detailTitle: "Poisoning and bites",
    icon: "shield-alert",
    warning: "Call 112 or 108 right away for snakebite, chemical poisoning, or sudden collapse.",
    steps: [
      { icon: "person", text: "Keep the person calm and as still as possible" },
      { icon: "ban", text: "Do not cut, suck, or tightly tourniquet a bite" },
      { icon: "watch", text: "Note the time and what was swallowed or bitten" },
      { icon: "ambulance", text: "Go to a hospital that can treat poisoning or snakebite" },
    ],
  },
  {
    id: "fainting",
    title: "Fainting and seizures",
    detailTitle: "Fainting and seizures",
    icon: "brain",
    warning: "Call 112 or 108 if a seizure lasts more than 5 minutes or the person does not wake.",
    steps: [
      { icon: "shield", text: "Clear space around the person and protect their head" },
      { icon: "clock", text: "Note the time the seizure or fainting started" },
      { icon: "ban", text: "Do not put anything in their mouth or hold them down" },
      { icon: "ambulance", text: "Place them on their side once the seizure stops and seek help" },
    ],
  },
  {
    id: "pregnancy",
    title: "Pregnancy emergencies",
    detailTitle: "Pregnancy emergencies",
    icon: "baby",
    warning: "Call 112 or 108 for heavy bleeding, severe pain, or reduced baby movements.",
    steps: [
      { icon: "person", text: "Help the person lie on their left side if comfortable" },
      { icon: "droplets", text: "Note any bleeding, fluid leak, or severe headache" },
      { icon: "phone", text: "Call emergency services and say it is a pregnancy emergency" },
      { icon: "ambulance", text: "Go to a hospital with maternity and emergency care" },
    ],
  },
];

export const helplines = [
  {
    id: "112",
    number: "112",
    label: "National Emergency",
    hint: "Tap to call",
  },
  {
    id: "108",
    number: "108",
    label: "Ambulance",
    hint: "Tap to call",
  },
];

export const defaultHealthCard = {
  name: "Ananya Rao",
  dateOfBirth: "14 August 1988",
  bloodGroup: "B+",
  abha: "",
  allergies: "Penicillin",
  conditions: "Asthma",
  medicines: "Salbutamol inhaler",
  surgeries: "None",
  contacts: [
    {
      name: "Kiran Rao",
      relation: "Spouse",
      phone: "+91 9XXXX XXXXX",
    },
  ],
  insurerId: "star",
  policyNumber: "",
  coverageAmount: "₹ 5,00,000",
  created: false,
};
