export type Member = { id: string; name: string };

export type ChatMessage = {
  memberId: string;
  text: string;
  poolieText: string;
};

export type OrderLine = {
  memberId: string;
  name: string;
  isVeg: boolean;
  dietLabel: "Veg" | "Egg" | "Non-veg";
  priceRupees: number;
  quantity: number;
  note: string | null;
};

export type Due = {
  memberId: string;
  itemRupees: number;
  sharedRupees: number;
  dueRupees: number;
};

export type Order = {
  restaurantId: string;
  restaurantName: string;
  poweredBy: string;
  feesAreEstimates: boolean;
  deliveryRupees: number;
  packagingRupees: number;
  platformFeeRupees: number;
  itemTotalRupees: number;
  discountRupees: number;
  couponCode: string | null;
  couponNote: string | null;
  couponAddressNote?: string | null;
  grandTotalRupees: number;
  lines: OrderLine[];
  dues: Due[];
  leftOff: { memberId: string; note: string }[];
  settlementText: string;
};

export type Dineout = {
  restaurantId: string;
  name: string;
  poweredBy: string;
  selectedTime: string;
  isFree: boolean;
  dealTitle: string;
  otherTimes: string[];
  perHeadRupees: number;
  booked: boolean;
};

export type Room = {
  id: string;
  hostelLabel: string;
  badge: string;
  members: Member[];
  messages: ChatMessage[];
  order: Order | null;
  dineout: Dineout | null;
};

export type Metric = {
  label: string;
  mae: number;
  wape: number;
  peakSlotRecall: number;
};

export type Streak = {
  hostelId: string;
  lateNightMean: number;
  pooledOrders: number;
  weeklyTarget: number;
  reward: string;
};

export type RadarPayload = {
  dataLabel: string;
  footnote: string;
  streakIntro: string;
  scenarioLine: string;
  metrics: Metric[];
  events: { examLateNight: number; fest: number; messClosed: number };
  streaks: Streak[];
  next7Days: { date: string; slot: string; orders: number }[];
  selectedOrders: number;
};

export type Heatmap = {
  dataLabel: string;
  date: string;
  weekday: string;
  cells: { hostelId: string; slot: string; orders: number }[];
};

export type Series = {
  dataLabel: string;
  hostelId: string;
  slot: string;
  points: { date: string; actual: number; forecast: number }[];
};

export type BatchResult = {
  dataLabel: string;
  tripsBefore: number;
  tripsAfter: number;
  tripsSaved: number;
  savedPerStudent: number;
  unlocked: boolean;
  etaChangeMinutes: number;
  joiners: number;
};
