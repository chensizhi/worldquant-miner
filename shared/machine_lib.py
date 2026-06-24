"""
Canonical WorldQuant Brain machine library.

This is the refactored, single-source-of-truth implementation that replaces
the identical copies previously found at:
- stone_age/python/pre_consultant_non_ai/machine_lib.py
- generation_one/naive-ollama/machine_lib.py
- generation_one/consultant-naive-ollama/machine_lib.py

And the slightly different variant at:
- stone_age/python/consultant/machine_lib.py
"""

import json
import logging
import re
import time
from collections import defaultdict
from itertools import product
from time import sleep
from typing import Dict, List, Optional, Tuple

import pandas as pd
import requests

from shared.auth import WorldQuantAuth
from shared.data_fields import fetch_data_fields, get_vector_fields, process_data_fields
from shared.operators import (
    ALL_OPS,
    ARSENAL_OPS,
    BASIC_OPS,
    GROUP_OPS,
    INACCESSIBLE_OPS,
    TS_OPS,
    TWIN_FIELD_OPS,
)
from shared.simulation import (
    build_simulation_data,
    check_alpha_submission,
    monitor_simulation_progress,
)

API_BASE_URL = "https://api.worldquantbrain.com"


class WorldQuantBrain:
    """Core interface for WorldQuant Brain API operations."""

    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        self.session = None
        self.basic_ops = BASIC_OPS
        self.ts_ops = TS_OPS
        self.ops_set = ALL_OPS
        self.inaccessible_ops = list(INACCESSIBLE_OPS)
        self.login()

    def login(self):
        """Initialize or refresh session with WorldQuant Brain."""
        auth = WorldQuantAuth(username=self.username, password=self.password)
        self.session = auth.session
        return self.session

    def _extract_inaccessible_operator(self, error_message: str) -> Optional[str]:
        """Extract the inaccessible operator from error message."""
        match = re.search(r'operator "([^"]+)"', error_message)
        if match:
            return match.group(1)
        return None

    def _has_inaccessible_operator(self, alpha: str) -> bool:
        """Check if alpha expression contains any inaccessible operators."""
        for op in self.inaccessible_ops:
            if op in alpha:
                logging.warning(f"Skipping alpha with inaccessible operator '{op}': {alpha}")
                return True
        return False

    def single_simulate(self, alpha_data: list, neut: str, region: str, universe: str) -> list:
        """Run a single alpha simulation."""
        logging.info("Starting single simulation for alpha")

        sim_data_list = build_simulation_data(alpha_data, region=region, universe=universe, neutralization=neut)
        results = []

        for sim_data in sim_data_list:
            try:
                if self._has_inaccessible_operator(sim_data["regular"]):
                    continue

                simulation_response = self.session.post(
                    f"{API_BASE_URL}/simulations", json=sim_data
                )
                if simulation_response.status_code == 401:
                    logging.info("Session expired, re-authenticating...")
                    self.login()
                    simulation_response = self.session.post(
                        f"{API_BASE_URL}/simulations", json=sim_data
                    )

                if simulation_response.status_code != 201:
                    logging.error(f"Simulation API error: {simulation_response.text}")
                    continue

                progress_url = simulation_response.headers.get("Location")
                if not progress_url:
                    logging.error("No Location header in response")
                    continue

                result = monitor_simulation_progress(self.session, progress_url)
                if result:
                    results.append(result)

            except Exception as e:
                logging.error(f"Error in simulation: {e}")
                sleep(60)
                self.login()
                continue

        return results

    def multi_simulate(self, alpha_pools: list, neut: str, region: str, universe: str, start: int = 0):
        """Run multiple alpha simulations in parallel (consultant variant)."""
        logging.info(f"Starting multi-simulate for {len(alpha_pools)} pools")

        for x, pool in enumerate(alpha_pools):
            if x < start:
                continue

            progress_urls = []
            logging.info(f"Processing pool {x+1}/{len(alpha_pools)}")

            for y, task in enumerate(pool):
                sim_data_list = build_simulation_data(task, region=region, universe=universe, neutralization=neut)
                logging.info(f"Generated simulation data for task {y+1}/{len(pool)}")

                try:
                    simulation_response = self.session.post(
                        f"{API_BASE_URL}/simulations", json=sim_data_list
                    )
                    if simulation_response.status_code == 401:
                        logging.info("Session expired, re-authenticating...")
                        self.login()
                        simulation_response = self.session.post(
                            f"{API_BASE_URL}/simulations", json=sim_data_list
                        )

                    if simulation_response.status_code != 201:
                        logging.error(f"Simulation API error: {simulation_response.text}")
                        continue

                    progress_url = simulation_response.headers.get("Location")
                    if not progress_url:
                        logging.error("No Location header in response")
                        continue

                    progress_urls.append(progress_url)

                except Exception as e:
                    logging.error(f"Error posting simulation: {e}")
                    sleep(600)
                    self.login()
                    continue

            self._monitor_progress(progress_urls)
            logging.info(f"Pool {x+1} simulations completed")

    def _monitor_progress(self, progress_urls: list):
        """Monitor simulation progress for multiple URLs."""
        for j, progress in enumerate(progress_urls):
            try:
                while True:
                    simulation_progress = self.session.get(progress)
                    retry_after = simulation_progress.headers.get("Retry-After", 0)
                    if not retry_after:
                        break
                    sleep(float(retry_after))

                status = simulation_progress.json().get("status")
                logging.info(f"Task {j+1} status: {status}")
                if status != "COMPLETE":
                    logging.warning(f"Task not complete: {progress}")

            except Exception as e:
                logging.error(f"Error monitoring progress: {e}")

    def generate_sim_data(self, alpha_list, region, uni, neut):
        """Build simulation data (delegates to shared utility)."""
        return build_simulation_data(alpha_list, region=region, universe=uni, neutralization=neut)

    def locate_alpha(self, alpha_id):
        """Get alpha metrics by ID."""
        alpha = self.session.get(f"{API_BASE_URL}/alphas/{alpha_id}")
        metrics = json.loads(alpha.content.decode("utf-8"))

        return [
            metrics["is"]["sharpe"],
            metrics["is"]["fitness"],
            metrics["is"]["turnover"],
            metrics["is"]["margin"],
            metrics["dateCreated"],
        ]

    def set_alpha_properties(
        self,
        alpha_id,
        name: str = None,
        color: str = None,
        selection_desc: str = "None",
        combo_desc: str = "None",
        tags: list = None,
    ):
        """Set alpha description parameters."""
        if tags is None:
            tags = ["ace_tag"]

        params = {
            "color": color,
            "name": name,
            "tags": tags,
            "category": None,
            "regular": {"description": None},
            "combo": {"description": combo_desc},
            "selection": {"description": selection_desc},
        }
        self.session.patch(f"{API_BASE_URL}/alphas/{alpha_id}", json=params)

    def check_submission(self, alpha_bag, gold_bag, start):
        """Check multiple alphas for submission eligibility."""
        depot = []
        for idx, g in enumerate(alpha_bag):
            if idx < start:
                continue
            if idx % 5 == 0:
                print(idx)
            if idx % 200 == 0:
                self.login()

            pc = check_alpha_submission(self.session, g)
            if pc == "sleep":
                sleep(100)
                self.login()
                alpha_bag.append(g)
            elif pc != pc:  # NaN check
                print("check self-correlation error")
                sleep(100)
                alpha_bag.append(g)
            elif pc == "fail":
                continue
            elif pc == "error":
                depot.append(g)
            else:
                print(g)
                gold_bag.append((g, pc))
        print(depot)
        return gold_bag

    def get_check_submission(self, alpha_id):
        """Check single alpha submission (delegates to shared utility)."""
        return check_alpha_submission(self.session, alpha_id)

    def get_vec_fields(self, fields):
        """Expand vector fields (delegates to shared utility)."""
        return get_vector_fields(fields)

    def get_datafields(
        self,
        instrument_type: str = "EQUITY",
        region: str = "USA",
        delay: int = 1,
        universe: str = "TOP3000",
        dataset_id: str = "",
        search: str = "",
    ):
        """Fetch data fields (delegates to shared utility)."""
        return fetch_data_fields(
            self.session,
            instrument_type=instrument_type,
            region=region,
            delay=delay,
            universe=universe,
            dataset_id=dataset_id,
            search=search,
        )

    def process_datafields(self, df, data_type):
        """Process data fields (delegates to shared utility)."""
        return process_data_fields(df, data_type)

    def view_alphas(self, gold_bag):
        """Display alpha metrics."""
        sharp_list = []
        for gold, pc in gold_bag:
            triple = self.locate_alpha(gold)
            info = [triple[2], triple[3], triple[4], triple[5], triple[6], triple[1]]
            info.append(pc)
            sharp_list.append(info)

        sharp_list.sort(reverse=True, key=lambda x: x[3])
        for i in sharp_list:
            print(i)

    def get_alphas(self, start_date, end_date, sharpe_th, fitness_th, region, alpha_num, usage):
        """Fetch alphas matching criteria."""
        next_alphas = []
        decay_alphas = []
        count = 0

        for i in range(0, alpha_num, 100):
            print(i)
            url_e = (
                f"{API_BASE_URL}/users/self/alphas?limit=100&offset={i}"
                f"&status=UNSUBMITTED%1FIS_FAIL&dateCreated%3E=2025-{start_date}"
                f"T00:00:00-04:00&dateCreated%3C2025-{end_date}"
                f"T00:00:00-04:00&is.fitness%3E{fitness_th}&is.sharpe%3E"
                f"{sharpe_th}&settings.region={region}&order=-is.sharpe&hidden=false&type!=SUPER"
            )
            url_c = (
                f"{API_BASE_URL}/users/self/alphas?limit=100&offset={i}"
                f"&status=UNSUBMITTED%1FIS_FAIL&dateCreated%3E=2025-{start_date}"
                f"T00:00:00-04:00&dateCreated%3C2025-{end_date}"
                f"T00:00:00-04:00&is.fitness%3C-{fitness_th}&is.sharpe%3C-"
                f"{sharpe_th}&settings.region={region}&order=is.sharpe&hidden=false&type!=SUPER"
            )
            urls = [url_e]
            if usage != "submit":
                urls.append(url_c)

            for url in urls:
                response = self.session.get(url)
                try:
                    alpha_list = response.json()["results"]
                    for j in range(len(alpha_list)):
                        alpha_id = alpha_list[j]["id"]
                        dateCreated = alpha_list[j]["dateCreated"]
                        sharpe = alpha_list[j]["is"]["sharpe"]
                        fitness = alpha_list[j]["is"]["fitness"]
                        turnover = alpha_list[j]["is"]["turnover"]
                        margin = alpha_list[j]["is"]["margin"]
                        longCount = alpha_list[j]["is"]["longCount"]
                        shortCount = alpha_list[j]["is"]["shortCount"]
                        decay = alpha_list[j]["settings"]["decay"]
                        exp = alpha_list[j]["regular"]["code"]
                        count += 1

                        if (longCount + shortCount) > 100:
                            if sharpe < -1.2:
                                exp = f"-{exp}"
                            rec = [alpha_id, exp, sharpe, turnover, fitness, margin, dateCreated, decay]
                            print(rec)
                            if turnover > 0.7:
                                rec.append(decay * 4)
                                decay_alphas.append(rec)
                            elif turnover > 0.6:
                                rec.append(decay * 3 + 3)
                                decay_alphas.append(rec)
                            elif turnover > 0.5:
                                rec.append(decay * 3)
                                decay_alphas.append(rec)
                            elif turnover > 0.4:
                                rec.append(decay * 2)
                                decay_alphas.append(rec)
                            elif turnover > 0.35:
                                rec.append(decay + 4)
                                decay_alphas.append(rec)
                            elif turnover > 0.3:
                                rec.append(decay + 2)
                                decay_alphas.append(rec)
                            else:
                                next_alphas.append(rec)
                except Exception:
                    print(f"{i} finished re-login")
                    self.login()

        print(f"count: {count}")
        return {"next": next_alphas, "decay": decay_alphas}

    def transform(self, next_alpha_recs, region):
        """Transform alpha records into {region: [[exp, decay], ...]} format."""
        output = []
        for rec in next_alpha_recs:
            decay = rec[-1]
            exp = rec[1]
            output.append([exp, decay])
        return {region: output}

    def prune(self, next_alpha_recs, region, prefix, keep_num):
        """Prune alphas keeping only top N per datafield."""
        output = []
        num_dict = defaultdict(int)
        for rec in next_alpha_recs:
            exp = rec[1]
            field = exp.split(prefix)[-1].split(",")[0]
            sharpe = rec[2]
            if sharpe < 0:
                field = f"-{field}"
            if num_dict[field] < keep_num:
                num_dict[field] += 1
                decay = rec[-1]
                exp = rec[1]
                output.append([exp, decay])
        return {region: output}

    def get_first_order(self, vec_fields, ops_set):
        """Generate first-order alpha expressions from fields and operators."""
        alpha_set = []
        for field in vec_fields:
            alpha_set.append(field)
            for op in ops_set:
                if op == "ts_percentage":
                    alpha_set += self.ts_comp_factory(op, field, "percentage", [0.5])
                elif op == "ts_decay_exp_window":
                    alpha_set += self.ts_comp_factory(op, field, "factor", [0.5])
                elif op == "ts_moment":
                    alpha_set += self.ts_comp_factory(op, field, "k", [2, 3, 4])
                elif op == "ts_entropy":
                    alpha_set += self.ts_comp_factory(op, field, "buckets", [10])
                elif op in TWIN_FIELD_OPS:
                    alpha_set += self.twin_field_factory(op, field, vec_fields)
                elif op.startswith("ts_") or op == "inst_tvr":
                    alpha_set += self.ts_factory(op, field)
                elif op.startswith("group_"):
                    alpha_set += self.group_factory(op, field, "usa")
                elif op.startswith("vector"):
                    alpha_set += self.vector_factory(op, field)
                elif op == "signed_power":
                    alpha_set.append(f"{op}({field}, 2)")
                else:
                    alpha_set.append(f"{op}({field})")
        return alpha_set

    def get_group_second_order_factory(self, first_order, group_ops, region):
        """Generate second-order group expressions."""
        second_order = []
        for fo in first_order:
            for group_op in group_ops:
                second_order += self.group_factory(group_op, fo, region)
        return second_order

    def get_ts_second_order_factory(self, first_order, ts_ops):
        """Generate second-order time-series expressions."""
        second_order = []
        for fo in first_order:
            for ts_op in ts_ops:
                second_order += self.ts_factory(ts_op, fo)
        return second_order

    def get_data_fields_csv(self, filename, prefix):
        """Load data fields from CSV file filtered by prefix."""
        df = pd.read_csv(filename, header=0, encoding="unicode_escape")
        return [row["field"] for _, row in df.iterrows() if row["field"].startswith(prefix)]

    def ts_arith_factory(self, ts_op, arith_op, field):
        """Generate ts(arith(field)) expressions."""
        first_order = f"{arith_op}({field})"
        return self.ts_factory(ts_op, first_order)

    def arith_ts_factory(self, arith_op, ts_op, field):
        """Generate arith(ts(field)) expressions."""
        first_order = self.ts_factory(ts_op, field)
        return [f"{arith_op}({fo})" for fo in first_order]

    def ts_group_factory(self, ts_op, group_op, field, region):
        """Generate ts(group(field)) expressions."""
        second_order = []
        first_order = self.group_factory(group_op, field, region)
        for fo in first_order:
            second_order += self.ts_factory(ts_op, fo)
        return second_order

    def group_ts_factory(self, group_op, ts_op, field, region):
        """Generate group(ts(field)) expressions."""
        second_order = []
        first_order = self.ts_factory(ts_op, field)
        for fo in first_order:
            second_order += self.group_factory(group_op, fo, region)
        return second_order

    def vector_factory(self, op, field):
        """Generate vector operator expressions."""
        return [f"{op}({field}, cap)"]

    def ts_factory(self, op, field):
        """Generate time-series expressions with standard windows."""
        days = [5, 22, 66, 120, 240]
        return [f"{op}({field}, {day})" for day in days]

    def ts_comp_factory(self, op, field, factor, paras):
        """Generate time-series expressions with extra parameters."""
        output = []
        l1 = [5, 22, 66, 240]
        comb = list(product(l1, paras))

        for day, para in comb:
            if isinstance(para, float):
                output.append(f"{op}({field}, {day}, {factor}={para:.1f})")
            elif isinstance(para, int):
                output.append(f"{op}({field}, {day}, {factor}={para})")

        return output

    def twin_field_factory(self, op, field, fields):
        """Generate twin-field operator expressions."""
        output = []
        days = [5, 22, 66, 240]
        outset = list(set(fields) - {field})

        for day in days:
            for counterpart in outset:
                output.append(f"{op}({field}, {counterpart}, {day})")

        return output

    def group_factory(self, op, field, region):
        """Generate group operator expressions with region-specific groups."""
        from shared.groups import get_region_groups
        groups = get_region_groups(region)

        output = []
        for group in groups:
            if op.startswith("group_vector"):
                output.append(f"{op}({field},cap,densify({group}))")
            elif op.startswith("group_percentage"):
                output.append(f"{op}({field},densify({group}),percentage=0.5)")
            else:
                output.append(f"{op}({field},densify({group}))")

        return output

    def trade_when_factory(self, op, field, region):
        """Generate trade_when expressions."""
        from shared.groups import get_trade_when_events
        open_events, exit_events = get_trade_when_events(field)

        output = []
        for oe in open_events:
            for ee in exit_events:
                output.append(f"{op}({oe}, {field}, {ee})")
        return output

    def load_task_pool(self, alpha_list: list, batch_size: int = 10, concurrent_batches: int = 10) -> list:
        """Split alpha list into pools of batches for concurrent processing."""
        pools = []
        current_pool = []
        current_batch = []

        for alpha in alpha_list:
            current_batch.append(alpha)
            if len(current_batch) >= batch_size:
                current_pool.append(current_batch)
                current_batch = []
                if len(current_pool) >= concurrent_batches:
                    pools.append(current_pool)
                    current_pool = []

        if current_batch:
            current_pool.append(current_batch)
        if current_pool:
            pools.append(current_pool)

        logging.info(f"Created {len(pools)} pools with {batch_size} alphas per batch")
        return pools
