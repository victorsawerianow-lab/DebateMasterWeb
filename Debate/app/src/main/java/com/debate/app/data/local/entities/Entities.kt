package com.debate.app.data.local.entities

import androidx.room.Entity
import androidx.room.ForeignKey
import androidx.room.PrimaryKey
import java.util.Date

@Entity(tableName = "debate_rounds")
data class DebateRound(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val date: Date,
    val motion: String,
    val competition: String,
    val partner: String,
    val roundsUserRole: String, // PM, LO, DPM, etc.
    val judge: String? = null,
    val result: String? = null, // "1st", "2nd", "Win", "Loss"
    val speakerPoints: Float? = null,
    val isCompleted: Boolean = false
)

@Entity(
    tableName = "speech_templates",
    foreignKeys = [
        ForeignKey(
            entity = DebateRound::class,
            parentColumns = ["id"],
            childColumns = ["roundId"],
            onDelete = ForeignKey.CASCADE
        )
    ]
)
data class SpeechTemplate(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val roundId: Long,
    val role: String,
    // Flexible content fields stored as JSON or simple text blocks
    // For simplicity in Phase 1, we use individual text columns for standard sections
    val intro: String = "",
    val definitions: String = "", // PM/LO typically
    val model: String = "",       // PM/LO
    val arguments: String = "",   // Core content
    val rebuttal: String = "",
    val summary: String = "",     // Whip/Summary
    val extension: String = ""    // Member
)

@Entity(
    tableName = "flow_entries",
    foreignKeys = [
        ForeignKey(
            entity = DebateRound::class,
            parentColumns = ["id"],
            childColumns = ["roundId"],
            onDelete = ForeignKey.CASCADE
        )
    ]
)
data class FlowEntry(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val roundId: Long,
    val speakerTeam: String, // OG, OO, CG, CO
    val content: String,
    val clashCategory: String? = null
)

@Entity(tableName = "problem_tags")
data class ProblemTag(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val category: String, // "Strategy", "Content", "Style", "Teamwork"
    val name: String,     // "No Roadmap", "Fast Speaking"
    val description: String? = null
)

@Entity(
    tableName = "debate_feedback",
    foreignKeys = [
        ForeignKey(
            entity = DebateRound::class,
            parentColumns = ["id"],
            childColumns = ["roundId"],
            onDelete = ForeignKey.CASCADE
        )
    ]
)
data class DebateFeedback(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val roundId: Long,
    val pointsToImprove: String, // Comma-separated IDs of ProblemTags, or JSON list
    val pointToPreserve: String,
    val detailedNotes: String
)

@Entity(tableName = "judging_sessions")
data class JudgingSession(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val date: Date,
    val motion: String,
    val competition: String? = null,
    val myCall: String,       // "OG>OO>CG>CO"
    val finalPanelCall: String,
    val gapAnalysis: String,  // Explanation of difference
    val improvementGoal: String
)
