package com.debate.app.data.local.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Transaction
import com.debate.app.data.local.entities.DebateFeedback
import com.debate.app.data.local.entities.DebateRound
import com.debate.app.data.local.entities.FlowEntry
import com.debate.app.data.local.entities.JudgingSession
import com.debate.app.data.local.entities.ProblemTag
import com.debate.app.data.local.entities.SpeechTemplate
import kotlinx.coroutines.flow.Flow

@Dao
interface DebateDao {
    // Round Operations
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertRound(round: DebateRound): Long

    @Query("SELECT * FROM debate_rounds ORDER BY date DESC")
    fun getAllRounds(): Flow<List<DebateRound>>

    @Query("SELECT * FROM debate_rounds WHERE id = :id")
    suspend fun getRoundById(id: Long): DebateRound?

    // Speech Template
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertSpeechTemplate(template: SpeechTemplate)

    @Query("SELECT * FROM speech_templates WHERE roundId = :roundId LIMIT 1")
    suspend fun getSpeechTemplateForRound(roundId: Long): SpeechTemplate?

    // Flow
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertFlowEntry(entry: FlowEntry)

    @Query("SELECT * FROM flow_entries WHERE roundId = :roundId")
    fun getFlowNotessForRound(roundId: Long): Flow<List<FlowEntry>>

    // Feedback
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertFeedback(feedback: DebateFeedback)

    @Query("SELECT * FROM debate_feedback WHERE roundId = :roundId LIMIT 1")
    suspend fun getFeedbackForRound(roundId: Long): DebateFeedback?
}

@Dao
interface ReferenceDao {
    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertProblemTags(tags: List<ProblemTag>)

    @Query("SELECT * FROM problem_tags ORDER BY category, name")
    fun getAllProblemTags(): Flow<List<ProblemTag>>

    @Query("SELECT * FROM problem_tags WHERE category = :category")
    fun getProblemTagsByCategory(category: String): Flow<List<ProblemTag>>
}

@Dao
interface JudgeDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertJudgingSession(session: JudgingSession)

    @Query("SELECT * FROM judging_sessions ORDER BY date DESC")
    fun getAllJudgingSessions(): Flow<List<JudgingSession>>
}
