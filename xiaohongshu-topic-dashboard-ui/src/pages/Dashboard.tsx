// 仪表盘页面 - 小红书热点话题分析

import { useState, useMemo, useEffect, useCallback } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import {
  Search,
  Download,
  TrendingUp,
  TrendingDown,
  Flame,
  FileText,
  RefreshCw,
  Filter,
  Calendar,
  ChevronDown,
  Eye,
  EyeOff,
} from 'lucide-react';
import { cn } from '../utils/cn';
import { useAuth } from '../context/AuthContext';
import { useTopics } from '../hooks/useTopics';
import { useCrawl } from '../hooks/useCrawl';
import { useExport } from '../hooks/useExport';
import { chartColors } from '../data/mockData';

// Format large numbers
const formatNumber = (num: number): string => {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M';
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K';
  }
  return num.toString();
};

// Format number with commas
const formatNumberWithCommas = (num: number): string => {
  return num.toLocaleString('en-US');
};

// Format sparkline axis values
const formatSparklineValue = (num: number): string => {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(0) + 'M';
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(0) + 'K';
  }
  return num.toString();
};

// Sparkline component for mini trend charts with axes
const Sparkline = ({ data, color }: { data: { date: string; value: number }[], color: string }) => {
  const values = data.map(d => d.value);
  const minValue = Math.min(...values);
  const maxValue = Math.max(...values);
  const range = maxValue - minValue;
  const padding = range * 0.1;
  const yMin = Math.max(0, minValue - padding);
  const yMax = maxValue + padding;

  const formatXAxisTick = (_date: string, index: number) => {
    if (index === 0) return '1日';
    if (index === 14) return '15日';
    if (index === data.length - 1) return '30日';
    return '';
  };

  return (
    <div className="w-[180px] h-[60px] flex-shrink-0 bg-gray-50/80 rounded-lg overflow-hidden">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 6, right: 6, bottom: 14, left: 28 }}>
          <defs>
            <linearGradient id={`sparkGradient-${color.replace('#', '')}`} x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor={color} stopOpacity={0.3} />
              <stop offset="100%" stopColor={color} stopOpacity={1} />
            </linearGradient>
          </defs>
          <XAxis
            dataKey="date"
            tick={{ fontSize: 8, fill: '#9CA3AF' }}
            tickLine={false}
            axisLine={{ stroke: '#E5E7EB', strokeWidth: 0.5 }}
            tickFormatter={formatXAxisTick}
            interval={0}
            tickMargin={2}
          />
          <YAxis
            domain={[yMin, yMax]}
            tick={{ fontSize: 8, fill: '#9CA3AF' }}
            tickLine={false}
            axisLine={{ stroke: '#E5E7EB', strokeWidth: 0.5 }}
            tickFormatter={formatSparklineValue}
            tickCount={3}
            width={24}
            tickMargin={2}
          />
          <Line
            type="monotone"
            dataKey="value"
            stroke={color}
            strokeWidth={1.5}
            dot={false}
            activeDot={false}
          />
          <Line
            type="monotone"
            dataKey="value"
            stroke="none"
            dot={(props: any) => {
              const { cx, cy, index } = props;
              if (index === data.length - 1) {
                return (
                  <circle
                    cx={cx}
                    cy={cy}
                    r={3}
                    fill={color}
                    stroke="white"
                    strokeWidth={1.5}
                  />
                );
              }
              return <circle cx={0} cy={0} r={0} fill="none" />;
            }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

// Custom tooltip component
const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-white rounded-xl shadow-xl border border-gray-100 p-4 min-w-[200px]">
        <p className="text-sm font-medium text-gray-600 mb-3 pb-2 border-b border-gray-100">
          {label}
        </p>
        <div className="space-y-2">
          {payload.map((entry: any, index: number) => (
            <div key={index} className="flex items-center justify-between gap-4">
              <div className="flex items-center gap-2">
                <div
                  className="w-3 h-3 rounded-full"
                  style={{ backgroundColor: entry.color }}
                />
                <span className="text-sm text-gray-700 truncate max-w-[120px]">
                  {entry.name}
                </span>
              </div>
              <span className="text-sm font-semibold text-gray-900">
                {formatNumberWithCommas(entry.value)}
              </span>
            </div>
          ))}
        </div>
      </div>
    );
  }
  return null;
};

// Get topic color by index
const getTopicColor = (index: number): string => {
  return chartColors[index % chartColors.length];
};

export function Dashboard() {
  const { user, logout } = useAuth();
  const {
    topics,
    categories,
    total,
    isLoading: isTopicsLoading,
    error: topicsError,
    updatedAt,
    serverTime,
    fetchTopics,
    refetch,
  } = useTopics();
  const {
    isLoading: isCrawling,
    startCrawling,
    error: crawlError,
  } = useCrawl(refetch);
  const {
    isExporting,
    exportData,
    error: exportError,
  } = useExport();

  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('全部分类');
  const [selectedTopics, setSelectedTopics] = useState<number[]>([]);
  const [timeRange, setTimeRange] = useState<'7d' | '30d' | '90d'>('30d');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [showCategoryDropdown, setShowCategoryDropdown] = useState(false);

  // 搜索防抖
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchQuery);
    }, 300);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  // 筛选条件变化时获取数据
  useEffect(() => {
    fetchTopics({
      search: debouncedSearch || undefined,
      category: selectedCategory,
      time_range: timeRange,
    });
  }, [debouncedSearch, selectedCategory, timeRange, fetchTopics]);

  // 准备图表数据
  const chartData = useMemo(() => {
    const selectedTopicData = topics.filter(t => selectedTopics.includes(t.id));
    if (selectedTopicData.length === 0) return [];

    const dateMap = new Map<string, any>();
    selectedTopicData.forEach(topic => {
      topic.trend_data.forEach(point => {
        if (!dateMap.has(point.date)) {
          dateMap.set(point.date, { date: point.date });
        }
        dateMap.get(point.date)[topic.topic_name] = point.value;
      });
    });

    return Array.from(dateMap.values());
  }, [topics, selectedTopics]);

  // 处理抓取操作
  const handleCrawl = useCallback(async () => {
    const success = await startCrawling();
    if (!success && crawlError) {
      alert(crawlError);
    }
  }, [startCrawling, crawlError]);

  // 处理导出操作
  const handleExport = useCallback(async () => {
    const topicIds = selectedTopics.length > 0 ? selectedTopics : undefined;
    const success = await exportData(topicIds, timeRange);
    if (!success && exportError) {
      alert(exportError);
    }
  }, [exportData, selectedTopics, timeRange, exportError]);

  // 切换话题选中状态
  const toggleTopicSelection = useCallback((topicId: number) => {
    setSelectedTopics(prev => {
      if (prev.includes(topicId)) {
        return prev.filter(id => id !== topicId);
      }
      return [...prev, topicId];
    });
  }, []);

  // 构建分类选项
  const categoryOptions = useMemo(() => {
    return ['全部分类', ...categories.map(c => c.name)];
  }, [categories]);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-[1920px] mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-[#FF2442] to-[#FF6B81] rounded-xl flex items-center justify-center shadow-lg shadow-red-200">
                <Flame className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">小红书热点分析</h1>
                <p className="text-xs text-gray-500">RED Topic Analytics</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <span className="text-gray-600">
                欢迎，{user?.username}
              </span>
              <button
                onClick={logout}
                className="text-gray-500 hover:text-red-500 text-sm"
              >
                退出登录
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-[1920px] mx-auto px-6 py-6">
        {/* Search & Filter Bar */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-5 mb-6">
          <div className="flex flex-wrap items-center gap-4">
            {/* Search Input */}
            <div className="relative flex-1 min-w-[300px]">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                placeholder="搜索话题关键词..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-12 pr-4 py-3 bg-gray-50 border border-gray-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-[#FF2442]/20 focus:border-[#FF2442] transition-all"
              />
            </div>

            {/* Category Filter */}
            <div className="relative">
              <button
                onClick={() => setShowCategoryDropdown(!showCategoryDropdown)}
                className="flex items-center gap-2 px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl text-sm text-gray-700 hover:bg-gray-100 transition-all min-w-[160px]"
              >
                <Filter className="w-4 h-4 text-gray-500" />
                <span className="flex-1 text-left">{selectedCategory}</span>
                <ChevronDown className={cn("w-4 h-4 text-gray-500 transition-transform", showCategoryDropdown && "rotate-180")} />
              </button>
              {showCategoryDropdown && (
                <div className="absolute top-full left-0 mt-2 w-full bg-white rounded-xl shadow-xl border border-gray-100 py-2 z-10">
                  {categoryOptions.map(category => (
                    <button
                      key={category}
                      onClick={() => {
                        setSelectedCategory(category);
                        setShowCategoryDropdown(false);
                      }}
                      className={cn(
                        "w-full px-4 py-2 text-left text-sm hover:bg-gray-50 transition-colors",
                        selectedCategory === category ? "text-[#FF2442] font-medium bg-red-50" : "text-gray-700"
                      )}
                    >
                      {category}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Time Range */}
            <div className="flex items-center gap-2 px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl text-sm text-gray-700">
              <Calendar className="w-4 h-4 text-gray-500" />
              <select
                value={timeRange}
                onChange={(e) => setTimeRange(e.target.value as '7d' | '30d' | '90d')}
                className="bg-transparent focus:outline-none cursor-pointer"
              >
                <option value="7d">近7天</option>
                <option value="30d">近30天</option>
                <option value="90d">近90天</option>
              </select>
            </div>

            {/* Crawl Button */}
            <button
              onClick={handleCrawl}
              disabled={isCrawling}
              className={cn(
                "flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-[#FF2442] to-[#FF6B81] text-white rounded-xl text-sm font-medium shadow-lg shadow-red-200 hover:shadow-xl hover:shadow-red-300 transition-all",
                isCrawling && "opacity-70 cursor-not-allowed"
              )}
            >
              <RefreshCw className={cn("w-4 h-4", isCrawling && "animate-spin")} />
              {isCrawling ? '抓取中...' : '开始抓取'}
            </button>

            {/* Export Button */}
            <button
              onClick={handleExport}
              disabled={isExporting}
              className={cn(
                "flex items-center gap-2 px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm text-gray-700 hover:bg-gray-50 transition-all",
                isExporting && "opacity-70 cursor-not-allowed"
              )}
            >
              {isExporting ? (
                <RefreshCw className="w-4 h-4 animate-spin" />
              ) : (
                <Download className="w-4 h-4" />
              )}
              {isExporting ? '导出中...' : '导出数据'}
            </button>
          </div>

          {/* Data Update Time */}
          <div className="mt-4 text-xs text-gray-500">
            数据更新时间：{updatedAt || '加载中...'}
          </div>
        </div>

        {/* Loading State */}
        {isTopicsLoading && (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-red-500"></div>
          </div>
        )}

        {/* Error State */}
        {topicsError && (
          <div className="text-center py-8 text-red-500">
            {topicsError}
            <button onClick={refetch} className="ml-2 underline">重试</button>
          </div>
        )}

        {/* Dashboard Grid */}
        {!isTopicsLoading && !topicsError && (
          <div className="grid grid-cols-12 gap-6">
            {/* Left Panel - Topic List */}
            <div className="col-span-12 lg:col-span-4 xl:col-span-3">
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="px-5 py-4 border-b border-gray-100">
                  <div className="flex items-center justify-between">
                    <h2 className="font-semibold text-gray-900">热门话题列表</h2>
                    <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded-full">
                      {total} 个话题
                    </span>
                  </div>
                </div>
                <div className="max-h-[calc(100vh-350px)] overflow-y-auto">
                  {topics.length === 0 ? (
                    <div className="text-center py-12 text-gray-500">
                      暂无话题数据
                    </div>
                  ) : (
                    topics.map((topic, index) => {
                      const isSelected = selectedTopics.includes(topic.id);
                      const color = getTopicColor(index);

                      return (
                        <div
                          key={topic.id}
                          className={cn(
                            "px-5 py-4 border-b border-gray-50 hover:bg-gray-50/50 transition-colors cursor-pointer",
                            isSelected && "bg-red-50/30"
                          )}
                          onClick={() => toggleTopicSelection(topic.id)}
                        >
                          <div className="flex items-start gap-3">
                            <div className="flex-shrink-0 w-8 h-8 flex items-center justify-center">
                              {isSelected ? (
                                <div
                                  className="w-6 h-6 rounded-full flex items-center justify-center"
                                  style={{ backgroundColor: color }}
                                >
                                  <Eye className="w-3 h-3 text-white" />
                                </div>
                              ) : (
                                <div className="w-6 h-6 rounded-full bg-gray-200 flex items-center justify-center">
                                  <EyeOff className="w-3 h-3 text-gray-500" />
                                </div>
                              )}
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center gap-2 mb-1">
                                <span className="text-xs font-medium text-gray-400">#{topic.rank}</span>
                                <span className="text-xs px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full">
                                  {topic.category}
                                </span>
                              </div>
                              <h3 className="font-medium text-gray-900 text-sm mb-2 truncate">
                                {topic.topic_name}
                              </h3>
                              <div className="grid grid-cols-2 gap-2">
                                <div className="flex items-center gap-1.5">
                                  <Flame className="w-3.5 h-3.5 text-orange-500" />
                                  <span className="text-xs text-gray-600">
                                    热度 <span className="font-semibold text-gray-900">{topic.heat_value}</span>
                                  </span>
                                </div>
                                <div className="flex items-center gap-1.5">
                                  <FileText className="w-3.5 h-3.5 text-blue-500" />
                                  <span className="text-xs text-gray-600">
                                    笔记 <span className="font-semibold text-gray-900">{topic.note_count}</span>
                                  </span>
                                </div>
                              </div>
                              <div className="mt-2 flex items-center justify-between gap-2">
                                <div className="flex items-center gap-1">
                                  {topic.growth_rate >= 0 ? (
                                    <TrendingUp className="w-3.5 h-3.5 text-green-500" />
                                  ) : (
                                    <TrendingDown className="w-3.5 h-3.5 text-red-500" />
                                  )}
                                  <span className={cn(
                                    "text-xs font-medium",
                                    topic.growth_rate >= 0 ? "text-green-600" : "text-red-600"
                                  )}>
                                    {topic.growth_rate >= 0 ? '+' : ''}{topic.growth_rate}%
                                  </span>
                                </div>
                                <Sparkline
                                  data={topic.trend_data}
                                  color={isSelected ? color : '#FF2442'}
                                />
                              </div>
                            </div>
                          </div>
                        </div>
                      );
                    })
                  )}
                </div>
              </div>
            </div>

            {/* Right Panel - Chart */}
            <div className="col-span-12 lg:col-span-8 xl:col-span-9">
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
                <div className="flex items-center justify-between mb-6">
                  <div>
                    <h2 className="font-semibold text-gray-900 text-lg">话题热度趋势分析</h2>
                    <p className="text-sm text-gray-500 mt-1">
                      展示已选话题近{timeRange === '7d' ? '7' : timeRange === '30d' ? '30' : '90'}天的热度变化趋势，点击左侧话题可切换显示
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-gray-500">已选 {selectedTopics.length} 个话题</span>
                  </div>
                </div>

                {/* Selected Topics Legend */}
                <div className="flex flex-wrap gap-3 mb-6 pb-4 border-b border-gray-100">
                  {topics.filter(t => selectedTopics.includes(t.id)).map((topic, index) => (
                    <div
                      key={topic.id}
                      className="flex items-center gap-2 px-3 py-1.5 bg-gray-50 rounded-lg"
                    >
                      <div
                        className="w-3 h-3 rounded-full"
                        style={{ backgroundColor: getTopicColor(index) }}
                      />
                      <span className="text-xs font-medium text-gray-700">{topic.topic_name}</span>
                      <button
                        onClick={() => toggleTopicSelection(topic.id)}
                        className="ml-1 text-gray-400 hover:text-gray-600"
                      >
                        ×
                      </button>
                    </div>
                  ))}
                </div>

                {/* Chart */}
                <div className="h-[500px]">
                  {selectedTopics.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart
                        data={chartData}
                        margin={{ top: 20, right: 30, left: 20, bottom: 20 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                        <XAxis
                          dataKey="date"
                          tick={{ fontSize: 12, fill: '#6B7280' }}
                          tickLine={{ stroke: '#E5E7EB' }}
                          axisLine={{ stroke: '#E5E7EB' }}
                          dy={10}
                        />
                        <YAxis
                          tick={{ fontSize: 12, fill: '#6B7280' }}
                          tickLine={{ stroke: '#E5E7EB' }}
                          axisLine={{ stroke: '#E5E7EB' }}
                          tickFormatter={(value) => formatNumber(value)}
                          dx={-10}
                          domain={['auto', 'auto']}
                          label={{
                            value: '热度值',
                            angle: -90,
                            position: 'insideLeft',
                            style: { textAnchor: 'middle', fill: '#9CA3AF', fontSize: 12 }
                          }}
                        />
                        <Tooltip content={<CustomTooltip />} />
                        <Legend
                          wrapperStyle={{
                            paddingTop: 20,
                            fontSize: 12,
                          }}
                        />
                        {topics
                          .filter(t => selectedTopics.includes(t.id))
                          .map((topic, index) => (
                            <Line
                              key={topic.id}
                              type="monotone"
                              dataKey={topic.topic_name}
                              stroke={getTopicColor(index)}
                              strokeWidth={2.5}
                              dot={{ r: 3, fill: getTopicColor(index), strokeWidth: 0 }}
                              activeDot={{ r: 6, fill: getTopicColor(index), strokeWidth: 2, stroke: '#fff' }}
                            />
                          ))}
                      </LineChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="h-full flex items-center justify-center">
                      <div className="text-center">
                        <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                          <TrendingUp className="w-8 h-8 text-gray-400" />
                        </div>
                        <p className="text-gray-500">请从左侧选择话题以查看趋势图</p>
                      </div>
                    </div>
                  )}
                </div>

                {/* Stats Summary */}
                {selectedTopics.length > 0 && (
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6 pt-6 border-t border-gray-100">
                    {topics
                      .filter(t => selectedTopics.includes(t.id))
                      .slice(0, 4)
                      .map((topic, index) => {
                        const trendData = topic.trend_data;
                        const latestValue = trendData[trendData.length - 1]?.value || 0;
                        const previousValue = trendData[trendData.length - 8]?.value || latestValue;
                        const weekChange = ((latestValue - previousValue) / previousValue * 100).toFixed(1);

                        return (
                          <div
                            key={topic.id}
                            className="p-4 rounded-xl bg-gray-50"
                            style={{ borderLeft: `4px solid ${getTopicColor(index)}` }}
                          >
                            <p className="text-xs text-gray-500 mb-1 truncate">{topic.topic_name}</p>
                            <p className="text-xl font-bold text-gray-900">{formatNumber(latestValue)}</p>
                            <div className="flex items-center gap-1 mt-1">
                              {Number(weekChange) >= 0 ? (
                                <TrendingUp className="w-3 h-3 text-green-500" />
                              ) : (
                                <TrendingDown className="w-3 h-3 text-red-500" />
                              )}
                              <span className={cn(
                                "text-xs font-medium",
                                Number(weekChange) >= 0 ? "text-green-600" : "text-red-600"
                              )}>
                                {Number(weekChange) >= 0 ? '+' : ''}{weekChange}%
                              </span>
                              <span className="text-xs text-gray-400">vs 上周</span>
                            </div>
                          </div>
                        );
                      })}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="mt-8 py-4 border-t border-gray-200 bg-white">
        <div className="max-w-[1920px] mx-auto px-6">
          <p className="text-center text-xs text-gray-400">
            小红书热点分析工具 · RED Topic Analytics Dashboard · 仅供学习研究使用
          </p>
        </div>
      </footer>
    </div>
  );
}
