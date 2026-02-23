// Mock data for Xiaohongshu topic analytics

export interface Topic {
  id: string;
  name: string;
  category: string;
  heatValue: number;
  postCount: number;
  growthRate: number;
  trendData: { date: string; value: number }[];
}

export const categories = [
  '全部分类',
  '美妆护肤',
  '穿搭时尚',
  '美食探店',
  '旅行攻略',
  '家居生活',
  '母婴育儿',
  '健身运动',
  '数码科技',
  '职场干货',
];

// Generate trend data for the last 30 days
const generateTrendData = (baseValue: number, volatility: number) => {
  const data: { date: string; value: number }[] = [];
  const today = new Date();
  
  for (let i = 29; i >= 0; i--) {
    const date = new Date(today);
    date.setDate(date.getDate() - i);
    const dateStr = `${date.getMonth() + 1}/${date.getDate()}`;
    
    // Generate realistic trending data with some randomness
    const trend = (29 - i) * (baseValue * 0.01); // Slight upward trend
    const noise = (Math.random() - 0.5) * volatility;
    const value = Math.max(1000, Math.round(baseValue + trend + noise));
    
    data.push({ date: dateStr, value });
  }
  
  return data;
};

export const mockTopics: Topic[] = [
  {
    id: '1',
    name: '#早C晚A护肤法',
    category: '美妆护肤',
    heatValue: 2847500,
    postCount: 156800,
    growthRate: 23.5,
    trendData: generateTrendData(2500000, 300000),
  },
  {
    id: '2',
    name: '#氛围感穿搭',
    category: '穿搭时尚',
    heatValue: 1923400,
    postCount: 98200,
    growthRate: 15.2,
    trendData: generateTrendData(1700000, 200000),
  },
  {
    id: '3',
    name: '#city walk打卡',
    category: '旅行攻略',
    heatValue: 1654300,
    postCount: 87600,
    growthRate: 42.8,
    trendData: generateTrendData(1200000, 250000),
  },
  {
    id: '4',
    name: '#减脂餐食谱',
    category: '美食探店',
    heatValue: 1432100,
    postCount: 76500,
    growthRate: 18.6,
    trendData: generateTrendData(1300000, 180000),
  },
  {
    id: '5',
    name: '#极简家居改造',
    category: '家居生活',
    heatValue: 1287600,
    postCount: 65400,
    growthRate: 12.3,
    trendData: generateTrendData(1150000, 150000),
  },
  {
    id: '6',
    name: '#新手化妆教程',
    category: '美妆护肤',
    heatValue: 1156200,
    postCount: 58900,
    growthRate: 8.7,
    trendData: generateTrendData(1050000, 120000),
  },
  {
    id: '7',
    name: '#帕梅拉健身',
    category: '健身运动',
    heatValue: 987400,
    postCount: 45200,
    growthRate: 25.4,
    trendData: generateTrendData(800000, 140000),
  },
  {
    id: '8',
    name: '#职场穿搭公式',
    category: '职场干货',
    heatValue: 876500,
    postCount: 38700,
    growthRate: 19.8,
    trendData: generateTrendData(750000, 100000),
  },
];

export const chartColors = [
  '#FF2442', // Xiaohongshu red
  '#3B82F6', // Blue
  '#10B981', // Green
  '#F59E0B', // Amber
  '#8B5CF6', // Purple
  '#EC4899', // Pink
  '#06B6D4', // Cyan
  '#F97316', // Orange
];
