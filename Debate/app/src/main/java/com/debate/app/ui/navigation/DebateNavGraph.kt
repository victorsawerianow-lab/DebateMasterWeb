package com.debate.app.ui.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable

sealed class Screen(val route: String) {
    object Dashboard : Screen("dashboard")
    object NewRound : Screen("new_round")
    object ActiveRound : Screen("active_round/{roundId}") {
        fun createRoute(roundId: Long) = "active_round/$roundId"
    }
    object Feedback : Screen("feedback/{roundId}") {
        fun createRoute(roundId: Long) = "feedback/$roundId"
    }
    object JudgeMode : Screen("judge_mode")
}

@Composable
fun DebateNavGraph(
    navController: NavHostController,
    startDestination: String = Screen.Dashboard.route
) {
    NavHost(
        navController = navController,
        startDestination = startDestination
    ) {
        composable(Screen.Dashboard.route) {
            // DashboardScreen(navController)
        }
        composable(Screen.NewRound.route) {
            // NewRoundScreen(navController)
        }
        composable(Screen.ActiveRound.route) { backStackEntry ->
             val roundId = backStackEntry.arguments?.getString("roundId")?.toLongOrNull() ?: 0L
             // ActiveRoundScreen(navController, roundId)
        }
    }
}
