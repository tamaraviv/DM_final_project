// Auto-generated analysis results for CORS-free loading
window.analysisResults = {
  "change_points": {
    "Hungary": [
      1989,
      1994,
      1999,
      2004
    ],
    "Bulgaria": [
      1989,
      1994,
      1999,
      2004
    ],
    "Romania": [
      1989,
      1994,
      1999,
      2004
    ],
    "Austria": [
      1984,
      1999
    ],
    "Greece": [
      1984,
      1989,
      1994,
      1999,
      2004
    ],
    "Italy": [
      1984,
      1989,
      2004
    ],
    "Slovenia": [
      1989,
      1994,
      2004
    ],
    "Czech Republic": [
      1989,
      1994,
      1999
    ],
    "Poland": [
      1989,
      1994,
      1999,
      2004
    ],
    "Slovakia": [
      1989,
      1994,
      2004
    ],
    "Germany": [
      1984,
      1994
    ]
  },
  "clustering": {
    "metrics": {
      "2": {
        "Silhouette": 0.3176165793545011,
        "Davies_Bouldin": 1.0505261057052757
      },
      "3": {
        "Silhouette": 0.3075505473922328,
        "Davies_Bouldin": 1.0935897613595096
      },
      "4": {
        "Silhouette": 0.28565479830841833,
        "Davies_Bouldin": 0.8382196049460906
      }
    },
    "best_k": 3,
    "assignments": {
      "Cluster_1": [
        "Austria",
        "Greece",
        "Italy",
        "Poland",
        "Germany"
      ],
      "Cluster_2": [
        "Hungary",
        "Slovenia",
        "Czech Republic",
        "Slovakia"
      ],
      "Cluster_3": [
        "Bulgaria",
        "Romania"
      ]
    }
  },
  "regression": {
    "linear_regression": {
      "RMSE": 5.434293379646133,
      "MAE": 4.295735453919714,
      "R2": 0.08353058743825892
    },
    "random_forest": {
      "RMSE": 2.587648737693926,
      "MAE": 1.827374193099522,
      "R2": 0.7922014762609951
    },
    "xgboost": {
      "RMSE": 2.4561843137467023,
      "MAE": 1.7395047626138498,
      "R2": 0.81277936236314
    },
    "feature_importance": {
      "Inflation": 0.4083,
      "GDP_per_capita": 0.1365,
      "Population_growth": 0.1272,
      "Unemployment": 0.117,
      "FDI": 0.1054,
      "Trade": 0.0568,
      "Military_Expenditure": 0.0488
    }
  },
  "impact_ranking": [
    {
      "rank": 1,
      "country": "Bulgaria",
      "group": "Neighbor",
      "impact_score": 0.8445,
      "gdp_decline": 4.37,
      "unemployment_war": 14.12
    },
    {
      "rank": 2,
      "country": "Hungary",
      "group": "Neighbor",
      "impact_score": 0.5727,
      "gdp_decline": 0.4,
      "unemployment_war": 8.97
    },
    {
      "rank": 3,
      "country": "Greece",
      "group": "Neighbor",
      "impact_score": 0.5716,
      "gdp_decline": -1.67,
      "unemployment_war": 10.36
    },
    {
      "rank": 4,
      "country": "Slovenia",
      "group": "Neighbor",
      "impact_score": 0.5426,
      "gdp_decline": -10.78,
      "unemployment_war": 7.24
    },
    {
      "rank": 5,
      "country": "Italy",
      "group": "Neighbor",
      "impact_score": 0.5222,
      "gdp_decline": 0.75,
      "unemployment_war": 10.95
    },
    {
      "rank": 6,
      "country": "Poland",
      "group": "Control",
      "impact_score": 0.4798,
      "gdp_decline": -10.66,
      "unemployment_war": 13.58
    },
    {
      "rank": 7,
      "country": "Romania",
      "group": "Neighbor",
      "impact_score": 0.4728,
      "gdp_decline": -12.4,
      "unemployment_war": 7.14
    },
    {
      "rank": 8,
      "country": "Slovakia",
      "group": "Control",
      "impact_score": 0.4578,
      "gdp_decline": -15.6,
      "unemployment_war": 13.88
    },
    {
      "rank": 9,
      "country": "Germany",
      "group": "Control",
      "impact_score": 0.4311,
      "gdp_decline": 0.27,
      "unemployment_war": 8.11
    },
    {
      "rank": 10,
      "country": "Czech Republic",
      "group": "Control",
      "impact_score": 0.3484,
      "gdp_decline": -12.39,
      "unemployment_war": 5.29
    },
    {
      "rank": 11,
      "country": "Austria",
      "group": "Neighbor",
      "impact_score": 0.317,
      "gdp_decline": -0.27,
      "unemployment_war": 4.4
    }
  ]
};
