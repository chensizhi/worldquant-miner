"""
Region-specific group configurations for WorldQuant Brain operators.

Extracted from the group_factory and trade_when_factory methods that were
duplicated across all machine_lib.py copies.
"""

from typing import List, Tuple

# Standard computed groups
BPS_GROUP = "bucket(rank(fnd28_value_05480/close), range='0.2, 1, 0.2')"
CAP_GROUP = "bucket(rank(cap), range='0.1, 1, 0.1')"
SECTOR_CAP_GROUP = "bucket(group_rank(cap,sector),range='0,1,0.1')"
VOL_GROUP = "bucket(rank(ts_std_dev(ts_returns(close,1),20)),range = '0.1,1,0.1')"

BASE_GROUPS = ["market", "sector", "industry", "subindustry", BPS_GROUP, CAP_GROUP, SECTOR_CAP_GROUP]

GROUP_3 = [
    "oth171_region_sector_long_d1_sector", "oth171_region_sector_short_d1_sector",
    "oth171_sector_long_d1_sector", "oth171_sector_short_d1_sector",
]

# --- Region-specific groups ---

CHN_GROUPS = (
    ['pv13_h_min2_sector', 'pv13_di_6l', 'pv13_rcsed_6l', 'pv13_di_5l', 'pv13_di_4l',
     'pv13_di_3l', 'pv13_di_2l', 'pv13_di_1l', 'pv13_parent', 'pv13_level']
    + ['sta1_top3000c30', 'sta1_top3000c20', 'sta1_top3000c10', 'sta1_top3000c2', 'sta1_top3000c5']
    + ['sta2_top3000_fact4_c10', 'sta2_top2000_fact4_c50', 'sta2_top3000_fact3_c20']
    + GROUP_3
)

TWN_GROUPS = (
    ['pv13_2_minvol_1m_sector', 'pv13_20_minvol_1m_sector', 'pv13_10_minvol_1m_sector',
     'pv13_5_minvol_1m_sector', 'pv13_10_f3_g2_minvol_1m_sector', 'pv13_5_f3_g2_minvol_1m_sector',
     'pv13_2_f4_g3_minvol_1m_sector']
    + ['sta1_allc50', 'sta1_allxjp_513_c50', 'sta1_allxjp_513_c20', 'sta1_allxjp_513_c2',
       'sta1_allc20', 'sta1_allxjp_513_c5', 'sta1_allxjp_513_c10', 'sta1_allc2', 'sta1_allc5']
    + ['sta2_allfactor_xjp_513_0', 'sta2_all_xjp_513_all_fact3_c20',
       'sta2_all_xjp_513_all_fact4_c20', 'sta2_all_xjp_513_all_fact4_c50']
    + ['oth455_relation_n2v_p50_q200_w1_pca_fact1_cluster_20',
       'oth455_relation_n2v_p10_q50_w3_kmeans_cluster_20',
       'oth455_relation_roam_w3_pca_fact2_cluster_5',
       'oth455_relation_n2v_p50_q50_w2_pca_fact2_cluster_10',
       'oth455_relation_n2v_p10_q200_w5_pca_fact2_cluster_20',
       'oth455_relation_n2v_p50_q50_w5_kmeans_cluster_5']
)

ASI_GROUPS = (
    ['pv13_20_minvol_1m_sector', 'pv13_5_f3_g2_minvol_1m_sector', 'pv13_10_f3_g2_minvol_1m_sector',
     'pv13_2_f4_g3_minvol_1m_sector', 'pv13_10_minvol_1m_sector', 'pv13_5_minvol_1m_sector']
    + ['sta1_allc50', 'sta1_allc10', 'sta1_minvol1mc50', 'sta1_minvol1mc20',
       'sta1_minvol1m_normc20', 'sta1_minvol1m_normc50']
    + ['oth455_partner_roam_w3_pca_fact1_cluster_5',
       'oth455_relation_roam_w3_pca_fact1_cluster_20',
       'oth455_relation_roam_w3_kmeans_cluster_20',
       'oth455_relation_n2v_p10_q200_w5_pca_fact1_cluster_20',
       'oth455_relation_n2v_p10_q200_w5_pca_fact1_cluster_20',
       'oth455_competitor_n2v_p10_q200_w1_kmeans_cluster_10']
)

USA_GROUPS = (
    ['pv13_h_min2_3000_sector', 'pv13_r2_min20_3000_sector', 'pv13_r2_min2_3000_sector',
     'pv13_r2_min2_3000_sector', 'pv13_h_min2_focused_pureplay_3000_sector']
    + ['sta1_top3000c50', 'sta1_allc20', 'sta1_allc10', 'sta1_top3000c20', 'sta1_allc5']
    + ['sta2_top3000_fact3_c50', 'sta2_top3000_fact4_c20', 'sta2_top3000_fact4_c10']
    + ['sta3_2_sector', 'sta3_3_sector', 'sta3_news_sector', 'sta3_peer_sector',
       'sta3_pvgroup1_sector', 'sta3_pvgroup2_sector', 'sta3_pvgroup3_sector', 'sta3_sec_sector']
    + ['rsk69_01c_1m', 'rsk69_57c_1m', 'rsk69_02c_2m', 'rsk69_5c_2m', 'rsk69_02c_1m',
       'rsk69_05c_2m', 'rsk69_57c_2m', 'rsk69_5c_1m', 'rsk69_05c_1m', 'rsk69_01c_2m']
    + ['oth455_competitor_n2v_p10_q50_w1_kmeans_cluster_10',
       'oth455_customer_n2v_p10_q50_w5_kmeans_cluster_10',
       'oth455_relation_n2v_p50_q200_w5_kmeans_cluster_20',
       'oth455_competitor_n2v_p50_q50_w3_kmeans_cluster_10',
       'oth455_relation_n2v_p50_q50_w3_pca_fact2_cluster_10',
       'oth455_partner_n2v_p10_q50_w2_pca_fact2_cluster_5',
       'oth455_customer_n2v_p50_q50_w3_kmeans_cluster_5',
       'oth455_competitor_n2v_p50_q200_w5_kmeans_cluster_20']
    + ['anl52_2000_backfill_d1_05c', 'anl52_3000_d1_05c', 'anl52_3000_backfill_d1_02c',
       'anl52_3000_backfill_d1_5c', 'anl52_3000_backfill_d1_05c', 'anl52_3000_d1_5c']
    + ['mdl10_group_name']
    + ['oth171_region_sector_long_d1_sector', 'oth171_region_sector_short_d1_sector',
       'oth171_sector_long_d1_sector', 'oth171_sector_short_d1_sector']
    + GROUP_3
)

HKG_GROUPS = (
    ['pv13_10_f3_g2_minvol_1m_sector', 'pv13_10_minvol_1m_sector', 'pv13_20_minvol_1m_sector',
     'pv13_2_minvol_1m_sector', 'pv13_5_minvol_1m_sector', 'pv13_1l_scibr', 'pv13_3l_scibr',
     'pv13_2l_scibr', 'pv13_4l_scibr', 'pv13_5l_scibr']
    + ['sta1_allc50', 'sta1_allc5', 'sta1_allxjp_513_c20', 'sta1_top2000xjp_513_c5']
    + ['sta2_all_xjp_513_all_fact4_c10', 'sta2_top2000_xjp_513_top2000_fact3_c10',
       'sta2_allfactor_xjp_513_13', 'sta2_top2000_xjp_513_top2000_fact3_c20']
    + ['oth455_relation_n2v_p10_q50_w5_kmeans_cluster_5',
       'oth455_relation_n2v_p10_q50_w4_kmeans_cluster_10',
       'oth455_relation_n2v_p10_q50_w1_kmeans_cluster_20',
       'oth455_partner_n2v_p50_q200_w4_kmeans_cluster_5',
       'oth455_partner_n2v_p10_q50_w4_pca_fact3_cluster_10',
       'oth455_customer_n2v_p50_q50_w1_kmeans_cluster_5']
)

KOR_GROUPS = (
    ['pv13_10_f3_g2_minvol_1m_sector', 'pv13_5_minvol_1m_sector', 'pv13_5_f3_g2_minvol_1m_sector',
     'pv13_2_minvol_1m_sector', 'pv13_20_minvol_1m_sector', 'pv13_2_f4_g3_minvol_1m_sector']
    + ['sta1_allc20', 'sta1_allc50', 'sta1_allc2', 'sta1_allc10', 'sta1_minvol1mc50',
       'sta1_allxjp_513_c10', 'sta1_top2000xjp_513_c50']
    + ['sta2_all_xjp_513_all_fact1_c50', 'sta2_top2000_xjp_513_top2000_fact2_c50',
       'sta2_all_xjp_513_all_fact4_c50', 'sta2_all_xjp_513_all_fact4_c5']
    + ['oth455_relation_n2v_p50_q200_w3_pca_fact3_cluster_5',
       'oth455_relation_n2v_p50_q50_w4_pca_fact2_cluster_10',
       'oth455_relation_n2v_p50_q200_w5_pca_fact2_cluster_5',
       'oth455_relation_n2v_p50_q200_w4_kmeans_cluster_10',
       'oth455_relation_n2v_p10_q50_w1_kmeans_cluster_10',
       'oth455_relation_n2v_p50_q50_w5_pca_fact1_cluster_20']
)

EUR_GROUPS = (
    ['pv13_5_sector', 'pv13_2_sector', 'pv13_v3_3l_scibr', 'pv13_v3_2l_scibr', 'pv13_2l_scibr',
     'pv13_52_sector', 'pv13_v3_6l_scibr', 'pv13_v3_4l_scibr', 'pv13_v3_1l_scibr']
    + ['sta1_allc10', 'sta1_allc2', 'sta1_top1200c2', 'sta1_allc20', 'sta1_top1200c10']
    + ['sta2_top1200_fact3_c50', 'sta2_top1200_fact3_c20', 'sta2_top1200_fact4_c50']
    + ['sta3_6_sector', 'sta3_pvgroup4_sector', 'sta3_pvgroup5_sector']
    + ['oth455_relation_n2v_p50_q200_w3_pca_fact1_cluster_5',
       'oth455_competitor_n2v_p50_q200_w4_kmeans_cluster_20',
       'oth455_competitor_n2v_p50_q200_w5_pca_fact1_cluster_10',
       'oth455_competitor_roam_w4_pca_fact2_cluster_20',
       'oth455_relation_n2v_p10_q200_w2_pca_fact2_cluster_20',
       'oth455_competitor_roam_w2_pca_fact3_cluster_20']
    + ['oth171_region_sector_long_d1_sector', 'oth171_region_sector_short_d1_sector',
       'oth171_sector_long_d1_sector', 'oth171_sector_short_d1_sector']
    + GROUP_3
)

GLB_GROUPS = (
    ['pv13_2_sector', 'pv13_10_sector', 'pv13_3l_scibr', 'pv13_2l_scibr', 'pv13_1l_scibr',
     'pv13_52_minvol_1m_all_delay_1_sector', 'pv13_52_minvol_1m_sector', 'pv13_52_minvol_1m_sector']
    + ['oth455_relation_n2v_p10_q200_w5_kmeans_cluster_5',
       'oth455_relation_n2v_p10_q50_w2_kmeans_cluster_5',
       'oth455_relation_n2v_p50_q200_w5_kmeans_cluster_5',
       'oth455_customer_n2v_p10_q50_w4_pca_fact3_cluster_20',
       'oth455_competitor_roam_w2_pca_fact1_cluster_10',
       'oth455_relation_n2v_p10_q200_w2_kmeans_cluster_5']
    + ['sta3_2_sector', 'sta3_3_sector', 'sta3_news_sector', 'sta3_peer_sector',
       'sta3_pvgroup1_sector', 'sta3_pvgroup2_sector', 'sta3_pvgroup3_sector', 'sta3_sec_sector']
    + ['sta1_allc20', 'sta1_allc10', 'sta1_allc50', 'sta1_allc5']
    + ['oth171_region_sector_long_d1_sector', 'oth171_region_sector_short_d1_sector',
       'oth171_sector_long_d1_sector', 'oth171_sector_short_d1_sector']
    + GROUP_3
)

JPN_GROUPS = (
    ['sta1_alljpn_513_c5', 'sta1_alljpn_513_c50', 'sta1_alljpn_513_c2', 'sta1_alljpn_513_c20']
    + ['sta2_top2000_jpn_513_top2000_fact3_c20', 'sta2_all_jpn_513_all_fact1_c5',
       'sta2_allfactor_jpn_513_9', 'sta2_all_jpn_513_all_fact1_c10']
    + ['oth455_customer_n2v_p50_q50_w5_kmeans_cluster_10',
       'oth455_customer_n2v_p50_q50_w4_kmeans_cluster_10',
       'oth455_customer_n2v_p50_q50_w3_kmeans_cluster_10',
       'oth455_customer_n2v_p50_q50_w2_kmeans_cluster_10',
       'oth455_customer_n2v_p50_q200_w5_kmeans_cluster_10',
       'oth455_customer_n2v_p50_q200_w5_kmeans_cluster_10']
    + ['pv13_2_minvol_1m_sector', 'pv13_2_f4_g3_minvol_1m_sector', 'pv13_10_minvol_1m_sector',
       'pv13_10_f3_g2_minvol_1m_sector', 'pv13_all_delay_1_parent', 'pv13_all_delay_1_level']
)

AMR_GROUPS = (
    ['sta3_news_sector', 'sta3_peer_sector', 'sta3_pvgroup1_sector', 'sta3_pvgroup2_sector',
     'sta3_pvgroup3_sector']
    + ['pv13_4l_scibr', 'pv13_1l_scibr', 'pv13_hierarchy_min51_f1_sector',
       'pv13_hierarchy_min2_600_sector', 'pv13_r2_min2_sector', 'pv13_h_min20_600_sector']
)

REGION_GROUPS = {
    "chn": CHN_GROUPS,
    "twn": TWN_GROUPS,
    "asi": ASI_GROUPS,
    "usa": USA_GROUPS,
    "hkg": HKG_GROUPS,
    "kor": KOR_GROUPS,
    "eur": EUR_GROUPS,
    "glb": GLB_GROUPS,
    "jpn": JPN_GROUPS,
    "amr": AMR_GROUPS,
}


def get_region_groups(region: str) -> List[str]:
    """
    Get the full list of groups for a region (base + region-specific).

    Args:
        region: Region code (e.g., "usa", "eur", "chn").

    Returns:
        Combined list of base groups and region-specific groups.
    """
    groups = list(BASE_GROUPS)
    region_specific = REGION_GROUPS.get(region.lower(), [])
    groups.extend(region_specific)
    return groups


def get_trade_when_events(field: str) -> Tuple[List[str], List[str]]:
    """
    Get open and exit event expressions for trade_when operators.

    Args:
        field: The data field to use in regression events.

    Returns:
        Tuple of (open_events, exit_events).
    """
    open_events = [
        "ts_arg_max(volume, 5) == 0",
        "ts_corr(close, volume, 20) < 0",
        "ts_corr(close, volume, 5) < 0",
        "ts_mean(volume,10)>ts_mean(volume,60)",
        "group_rank(ts_std_dev(returns,60), sector) > 0.7",
        "ts_zscore(returns,60) > 2",
        "ts_skewness(returns,120)> 0.7",
        "ts_arg_min(volume, 5) > 3",
        "ts_std_dev(returns, 5) > ts_std_dev(returns, 20)",
        "ts_arg_max(close, 5) == 0",
        "ts_arg_max(close, 20) == 0",
        "ts_corr(close, volume, 5) > 0",
        "ts_corr(close, volume, 5) > 0.3",
        "ts_corr(close, volume, 5) > 0.5",
        "ts_corr(close, volume, 20) > 0",
        "ts_corr(close, volume, 20) > 0.3",
        "ts_corr(close, volume, 20) > 0.5",
        f"ts_regression(returns, {field}, 5, lag = 0, rettype = 2) > 0",
        f"ts_regression(returns, {field}, 20, lag = 0, rettype = 2) > 0",
        "ts_regression(returns, ts_step(20), 20, lag = 0, rettype = 2) > 0",
        "ts_regression(returns, ts_step(5), 5, lag = 0, rettype = 2) > 0",
    ]

    exit_events = [
        "abs(returns) > 0.1",
        "-1",
        "days_from_last_change(ern3_pre_reptime) > 20",
    ]

    return open_events, exit_events
