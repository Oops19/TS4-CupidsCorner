#
# License: https://creativecommons.org/licenses/by/4.0/ https://creativecommons.org/licenses/by/4.0/legalcode
# © 2026 https://github.com/Oops19
#


from typing import Any, List, Set, Tuple

from cupids_corner.modinfo import ModInfo
from protocolbuffers import GameplaySaveData_pb2

from sims.sim_info_types import Age
from distributor.ops import ShowMatchmakingDialog
from matchmaking.matchmaking_profiles import MatchmakingData

from sims4communitylib.utils.common_injection_utils import CommonInjectionUtils
from sims4communitylib.utils.common_log_registry import CommonLogRegistry, CommonLog
from ts4lib.utils.resilent_injections.argument_updater import ArgumentsUpdater
from ts4lib.utils.resilent_injections.injection_utility import InjectionUtility

log: CommonLog = CommonLogRegistry.get().register_log(ModInfo.get_identity(), 'CupidsCorner')

log.enable()
log.debug(f"Starting {ModInfo.get_identity().name} v{ModInfo.get_identity().version}")


class CupidsCorner:
    def __init__(self):
        rv = True
        rv = rv & InjectionUtility.check_signature(ModInfo.get_identity(), ShowMatchmakingDialog, '__init__', {'selected_ages': (3, List[Age])})
        rv = rv & InjectionUtility.check_signature(ModInfo.get_identity(), MatchmakingData, MatchmakingData.load_actor_data.__name__, {'actor_save_data': (1, 'GameplaySaveData_pb2.MatchmakingActorData()')})
        if rv:
            self.inject()
        else:
            log.warn(f"Method signatures changed. Mod disabled itself.")

    @staticmethod
    def patch_value(var_name: str, var_value: Any):
        if var_name == "selected_ages":
            if isinstance(var_value, Set) or isinstance(var_value, Tuple):
                # this is not here for fun, it's because EA doesn't care about their own method signatures
                var_value = list(var_value)
            if isinstance(var_value, List):
                var_value.append(Age.TEEN)
        return var_value

    @staticmethod
    def inject():

        # class ShowMatchmakingDialog:
        # def __init__(self, sim_id:'int', trait_ids:'List[int]', selected_ages:'List[Age]', selected_traits_ids:'List[int]', cooldown_mins_left:'int',
        #   num_contact_actions:'int', list_mm_profiles:'List[MatchmakingProfile]', saved_profiles:'List[MatchmakingProfile]', max_save:'int',
        #   max_contact:'int', attracted_options:'List[Gender]', woohoo_options:'List[Gender]', res_key:'Key', min_download_count:'str',
        #   upload_time_range_start:'str', update_time_range_end:'str', bg_res_key:'Key',
        #   gallery_sims_enabled:'bool', gallery_sims_favorites_only_enabled:'bool', remote_ids_on_cooldown:'Set[str]',
        #   is_update:'bool'=False, is_traits_display_update:'bool'=False) -> 'None':
        @CommonInjectionUtils.inject_safely_into(ModInfo.get_identity(), ShowMatchmakingDialog, '__init__')
        def _unlock_matchmaking_dialog_for_teens(original, self, *args, **kwargs):
            args, kwargs = ArgumentsUpdater.update(args, kwargs, "selected_ages", 3, CupidsCorner.patch_value)
            return original(self, *args, **kwargs)

        # class MatchmakingData:
        # def load_actor_data(self, actor_save_data:'GameplaySaveData_pb2.MatchmakingActorData()'):
        @CommonInjectionUtils.inject_safely_into(ModInfo.get_identity(), MatchmakingData, MatchmakingData.load_actor_data.__name__)
        def _unlock_matchmaking_data_for_teens(original, self, *args, **kwargs):
            rv = original(self, *args, **kwargs)
            selected_ages = getattr(self, 'selected_ages', None)
            if isinstance(selected_ages, List) or isinstance(selected_ages, Tuple):
                selected_ages = set(selected_ages)
            elif not isinstance(selected_ages, Set):
                log.warn(f"MatchmakingData.load_actor_data: 'selected_ages' is '{selected_ages}: {type(selected_ages)}'. Patching may fail!")
                selected_ages = set()
            selected_ages.add(Age.TEEN)
            setattr(self, 'selected_ages', selected_ages)
            return rv


CupidsCorner()
log.debug(f'initialized')
