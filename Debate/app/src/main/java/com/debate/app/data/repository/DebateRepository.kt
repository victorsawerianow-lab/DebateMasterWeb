package com.debate.app.data.repository

import com.debate.app.data.local.dao.DebateDao
import com.debate.app.data.local.dao.JudgeDao
import com.debate.app.data.local.dao.ReferenceDao
import com.debate.app.data.local.entities.DebateFeedback
import com.debate.app.data.local.entities.DebateRound
import com.debate.app.data.local.entities.FlowEntry
import com.debate.app.data.local.entities.JudgingSession
import com.debate.app.data.local.entities.ProblemTag
import com.debate.app.data.local.entities.SpeechTemplate
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject
import javax.inject.Singleton

interface DebateRepository {
    // Rounds
    fun getRecentRounds(): Flow<List<DebateRound>>
    suspend fun getRound(id: Long): DebateRound?
    suspend fun saveRound(round: DebateRound): Long

    // Speech
    suspend fun getSpeechTemplate(roundId: Long): SpeechTemplate?
    suspend fun saveSpeechTemplate(template: SpeechTemplate)

    // Flow
    fun getFlow(roundId: Long): Flow<List<FlowEntry>>
    suspend fun addFlowEntry(entry: FlowEntry)

    // Feedback & Problems
    fun getAllProblemTags(): Flow<List<ProblemTag>>
    suspend fun getFeedback(roundId: Long): DebateFeedback?
    suspend fun saveFeedback(feedback: DebateFeedback)

    // Judge
    fun getJudgingSessions(): Flow<List<JudgingSession>>
    suspend fun saveJudgingSession(session: JudgingSession)
}

@Singleton
class DebateRepositoryImpl @Inject constructor(
    private val debateDao: DebateDao,
    private val referenceDao: ReferenceDao,
    private val judgeDao: JudgeDao
) : DebateRepository {

    override fun getRecentRounds(): Flow<List<DebateRound>> = debateDao.getAllRounds()

    override suspend fun getRound(id: Long): DebateRound? = debateDao.getRoundById(id)

    override suspend fun saveRound(round: DebateRound): Long = debateDao.insertRound(round)

    override suspend fun getSpeechTemplate(roundId: Long): SpeechTemplate? = debateDao.getSpeechTemplateForRound(roundId)

    override suspend fun saveSpeechTemplate(template: SpeechTemplate) = debateDao.insertSpeechTemplate(template)

    override fun getFlow(roundId: Long): Flow<List<FlowEntry>> = debateDao.getFlowNotessForRound(roundId)

    override suspend fun addFlowEntry(entry: FlowEntry) = debateDao.insertFlowEntry(entry)

    override fun getAllProblemTags(): Flow<List<ProblemTag>> = referenceDao.getAllProblemTags()

    override suspend fun getFeedback(roundId: Long): DebateFeedback? = debateDao.getFeedbackForRound(roundId)

    override suspend fun saveFeedback(feedback: DebateFeedback) = debateDao.insertFeedback(feedback)

    override fun getJudgingSessions(): Flow<List<JudgingSession>> = judgeDao.getAllJudgingSessions()

    override suspend fun saveJudgingSession(session: JudgingSession) = judgeDao.insertJudgingSession(session)
}
