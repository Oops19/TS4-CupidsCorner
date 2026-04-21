#
# License: https://creativecommons.org/licenses/by/4.0/ https://creativecommons.org/licenses/by/4.0/legalcode
# © 2026 https://github.com/Oops19
#


from typing import Any, List, Set, Tuple, Dict

import filters
from cupids_corner.modinfo import ModInfo
from filters.tunable import AgeFilterTerm
from protocolbuffers import GameplaySaveData_pb2

from sims.sim_info_types import Age
from distributor.ops import ShowMatchmakingDialog
from matchmaking.matchmaking_profiles import MatchmakingData

from sims4communitylib.utils.common_injection_utils import CommonInjectionUtils
from sims4communitylib.utils.common_log_registry import CommonLogRegistry, CommonLog
from sims4communitylib.utils.sims.common_age_utils import CommonAgeUtils
from sims4communitylib.utils.sims.common_sim_utils import CommonSimUtils
from ts4lib.utils.resilent_injections.argument_updater import ArgumentsUpdater
from ts4lib.utils.resilent_injections.injection_utility import InjectionUtility
from ts4lib.utils.tuning_helper import TuningHelper

log: CommonLog = CommonLogRegistry.get().register_log(ModInfo.get_identity(), 'CupidsCorner')

log.enable()
log.debug(f"Starting {ModInfo.get_identity().name} v{ModInfo.get_identity().version}")


class CupidsCorner:
    def __init__(self):
        rv = True
        # class ShowMatchmakingDialog:
        # def __init__(self, sim_id:'int', trait_ids:'List[int]', selected_ages:'List[Age]', selected_traits_ids:'List[int]', cooldown_mins_left:'int', num_contact_actions:'int', list_mm_profiles:'List[MatchmakingProfile]', saved_profiles:'List[MatchmakingProfile]', max_save:'int', max_contact:'int', attracted_options:'List[Gender]', woohoo_options:'List[Gender]', res_key:'Key', min_download_count:'str', upload_time_range_start:'str', update_time_range_end:'str', bg_res_key:'Key', gallery_sims_enabled:'bool', gallery_sims_favorites_only_enabled:'bool', remote_ids_on_cooldown:'Set[str]', is_update:'bool'=False, is_traits_display_update:'bool'=False) -> 'None':
        #     __init__ 0     1      1*     2                      3             3*          ...
        #                    args[0]                              args[2]
        rv = rv & InjectionUtility.check_signature(ModInfo.get_identity(), ShowMatchmakingDialog, '__init__', {'sim_id': (1, 'int')})
        rv = rv & InjectionUtility.check_signature(ModInfo.get_identity(), ShowMatchmakingDialog, '__init__', {'selected_ages': (3, List[Age])})

        # class ShowMatchmakingDialog:
        # def load_actor_data(self, actor_save_data:'GameplaySaveData_pb2.MatchmakingActorData()'):
        #     load_actor_data 0     1                1*
        #                           args[0]
        rv = rv & InjectionUtility.check_signature(ModInfo.get_identity(), MatchmakingData, MatchmakingData.load_actor_data.__name__, {'actor_save_data': (1, 'GameplaySaveData_pb2.MatchmakingActorData()')})
        if rv:
            self.inject()
        else:
            log.warn(f"Method signatures changed. Mod disabled itself.")

    @staticmethod
    def patch_value(var_name: str, var_value: Any):
        if var_name == "selected_ages":
            if isinstance(var_value, Set) or isinstance(var_value, Tuple):
                var_value = [Age.TEEN, ]
        return var_value

    @staticmethod
    def inject():
        @CommonInjectionUtils.inject_safely_into(ModInfo.get_identity(), ShowMatchmakingDialog, '__init__')
        def _unlock_matchmaking_dialog_for_teens(original, self, *args, **kwargs):
            try:
                if 'sim_id' in kwargs:
                    sim_id = kwargs['sim_id']
                else:
                    sim_id = args[0]
                sim_info = CommonSimUtils.get_sim_info(sim_id)
                sim_age = int(CommonAgeUtils.get_age(sim_info))
                th = TuningHelper()
                # tunings: Set = th.get_tunings('SIM_FILTER', 'filter_Ages_YAE_Matchmaking*')
                tunings = set()
                tunings_dict: Dict = th.get_tuning_dict('SIM_FILTER', ['filter_Ages_YAE_Matchmaking*', ])
                for k, v in tunings_dict.items():
                    log.debug(f"{k}: {v}")
                    tuning, instance_manager, tuning_name = v
                    tunings.add(tuning)

                if sim_age == 8:  # int(Age.TEEN)
                    _min_age = 4
                    _max_age = 4
                    _ideal_age = 4
                    args, kwargs = ArgumentsUpdater.update(args, kwargs, "selected_ages", 2, CupidsCorner.patch_value)
                    for tuning in tunings:
                        log.debug(f"tuning {tuning}")
                        _filter_terms = getattr(tuning, '_filter_terms')
                        log.debug(f"\t_filter_terms {_filter_terms}")

                        if _filter_terms:
                            new_filter_terms: List = []
                            for _filter_term in _filter_terms:
                                log.debug(f"\t? {_filter_term}")
                                if f"{_filter_term}".startswith('AgeFilterTerm'):
                                    log.debug(f"\t\tage_filter_term {_filter_term}")
                                    _filter_term = AgeFilterTerm(min_value=_min_age, max_value=_max_age, ideal_value=_ideal_age, invert_score=False, minimum_filter_score=0, force_filter_term=True)
                                    log.debug(f"\t\t\t patched")
                                    log.debug(f"\t\tage_filter_term {_filter_term}")
                                new_filter_terms.append(_filter_term)
                            setattr(tuning, '_filter_terms', tuple(new_filter_terms))
                else:
                    _min_age = 5
                    _max_age = 7
                    _ideal_age = 6
                    #         _max_value_int: <class 'str'> = 7: <class 'int'>
                    #         _min_value_int: <class 'str'> = 5: <class 'int'>
                    # _is_comparable
                    # inspect sim_filter filter_Ages_YAE_Matchmaking_BlindDate_Job _filter_terms
                    # inspect filter_Ages_YAE_Matchmaking_BlindDate filter_Ages_YAE_Matchmaking_BlindDate
                    # inspect sim_filter filter_Ages_YAE_Matchmaking_BlindDate_Job _filter_terms.AgeFilterTerm
                    #         _ideal_value_int: <class 'str'> = 6: <class 'int'>
                    #         _is_comparable: <class 'str'> = <bound method BaseFilterTerm._is_comparable of AgeFilterTerm(force_filter_term=True, ideal_value=Age.ADULT, invert_score=False, max_value=Age.ELDER, min_value=Age.YOUNGADULT, minimum_filter_score=0.0)>: <class 'method'>
                    #         _max_value_int: <class 'str'> = 7: <class 'int'>
                    #         _min_value_int: <class 'str'> = 5: <class 'int'>

            except Exception as e:
                log.error(f"ShowMatchmakingDialog.__init__ failed", exception=e, throw=False)
            return original(self, *args, **kwargs)


        r""" 
        class MatchmakingData:
        
            def __init__(self, sim_id:'int', num_contact_actions:'int') -> 'None':
                self._sim_id = sim_id
        """
        r"""
        @CommonInjectionUtils.inject_safely_into(ModInfo.get_identity(), MatchmakingData, '__init__')
        def _unlock_matchmaking_data_init_for_teens(original, self, *args, **kwargs):
            sim_id = self._sim_id
            sim_info = CommonSimUtils.get_sim_info(sim_id)
            sim_age = int(CommonAgeUtils.get_age(sim_info))
            if sim_age == 8:  # int(Age.TEEN)
                log.debug(f"MatchmakingData instance created by teen")
                self.selected_ages = {Age.TEEN, }
            else:
                log.debug(f"MatchmakingData instance created by adult")
                self.selected_ages.remove(Age.TEEN)
                if len(self.selected_ages) == 0:
                    self.selected_ages = {Age.YOUNGADULT, Age.ADULT, Age.ELDER, }
        """
        @CommonInjectionUtils.inject_safely_into(ModInfo.get_identity(), MatchmakingData, MatchmakingData.load_actor_data.__name__)
        def _unlock_matchmaking_data_for_teens(original, self, *args, **kwargs):
            rv = original(self, *args, **kwargs)
            sim_id = self._sim_id
            sim_info = CommonSimUtils.get_sim_info(sim_id)
            sim_age = int(CommonAgeUtils.get_age(sim_info))
            if sim_age == 8:  # int(Age.TEEN)
                log.debug(f"MatchmakingData load_actor_data called by teen")
                self.selected_ages = {Age.TEEN, }
            else:
                log.debug(f"MatchmakingData load_actor_data called by adult")
                self.selected_ages.remove(Age.TEEN)
                if len(self.selected_ages) == 0:
                    self.selected_ages = {Age.YOUNGADULT, Age.ADULT, Age.ELDER, }
            return rv


CupidsCorner()
log.debug(f'initialized')
