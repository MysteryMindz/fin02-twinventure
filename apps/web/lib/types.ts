export type BusinessCase = {
  name:string;description:string;archetype:"order_based";location:string;currency:"INR";
  capital:number;setup_cost:number;daily_orders:number;operating_days:number;
  price:number;reference_price:number;variable_cost:number;fixed_cost:number;marketing:number;
  reference_marketing:number;marketing_reference_scale:number;marketing_strength:number;price_elasticity:number;
  capacity_per_day:number;staff_capacity_per_day:number;stock_limit_per_month:number;
  competitor_multiplier:number;monthly_growth:number;demand_volatility:number;cost_volatility:number;months:number;
  source_type:"synthetic"|"founder_estimate"|"observed";
};
export type Shock = {demand_drop:number;competitor_pressure:number;supply_increase:number;marketing_change:number;start_month:number;duration_months:number};
export type Monthly = {month:number;demand:number;orders:number;unmet_orders:number;revenue:number;variable_costs:number;fixed_costs:number;marketing:number;operating_profit:number;closing_cash:number;shock_active:boolean};
export type Finance = {model_version:string;after_setup_cash:number;monthly:Monthly[];summary:{total_revenue:number;total_operating_profit:number;closing_cash:number;first_cash_shortfall_month:number|null;payback_month:number|null;break_even_monthly_orders:number|null;break_even_daily_whole_orders:number|null;break_even_feasible:boolean;minimum_cash:number;capital_gap:number;maximum_monthly_capacity:number;monthly_bottleneck:string}};
export type Quantile = {p10:number;p50:number;p90:number};
export type Simulation = {seed:number;runs:number;run_id?:string;summary:{cash_shortfall_frequency:number;capacity_bottleneck_frequency:number;closing_cash:Quantile;positive_closing_cash_frequency:number};monthly:{month:number;cash:Quantile;profit:Quantile;orders:Quantile}[];disclaimer:string};
export type Attack = {status:string;evaluated_candidates:number;worst_feasible_shock:Shock;lowest_cash:number;first_cash_shortfall_month:number|null;closing_cash:number;shock_budget:number};
export type Rescue = {status:string;baseline:{closing_cash:number;minimum_cash:number;first_shortfall:number|null};candidates:{name:string;upfront_cost:number;assumptions:string;changes:Record<string,number>;forecast_closing_cash:number;cash_target_met:boolean;paired:{mean_improvement:number;delta_closing_cash:Quantile;base_cash_shortfall_frequency:number;changed_cash_shortfall_frequency:number}}[]};
export const initialShock:Shock={demand_drop:0,competitor_pressure:0,supply_increase:0,marketing_change:0,start_month:1,duration_months:60};
export const initialCase:BusinessCase={name:"Coffee Kiosk (Synthetic Demo)",description:"Illustrative order-based business; not a measured market forecast",archetype:"order_based",location:"Chennai, India (hypothetical)",currency:"INR",capital:400000,setup_cost:250000,daily_orders:60,operating_days:26,price:120,reference_price:120,variable_cost:50,fixed_cost:80000,marketing:15000,reference_marketing:15000,marketing_reference_scale:15000,marketing_strength:.35,price_elasticity:.8,capacity_per_day:100,staff_capacity_per_day:100,stock_limit_per_month:100000,competitor_multiplier:1,monthly_growth:0,demand_volatility:.18,cost_volatility:.08,months:12,source_type:"synthetic"};
