package com.debate.app.data.local.database

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import androidx.sqlite.db.SupportSQLiteDatabase
import com.debate.app.data.local.dao.DebateDao
import com.debate.app.data.local.dao.JudgeDao
import com.debate.app.data.local.dao.ReferenceDao
import com.debate.app.data.local.entities.DebateFeedback
import com.debate.app.data.local.entities.DebateRound
import com.debate.app.data.local.entities.FlowEntry
import com.debate.app.data.local.entities.JudgingSession
import com.debate.app.data.local.entities.ProblemTag
import com.debate.app.data.local.entities.SpeechTemplate
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

@Database(
    entities = [
        DebateRound::class,
        SpeechTemplate::class,
        FlowEntry::class,
        ProblemTag::class,
        DebateFeedback::class,
        JudgingSession::class
    ],
    version = 1,
    exportSchema = false
)
@TypeConverters(Converters::class)
abstract class AppDatabase : RoomDatabase() {

    abstract fun debateDao(): DebateDao
    abstract fun referenceDao(): ReferenceDao
    abstract fun judgeDao(): JudgeDao

    companion object {
        @Volatile
        private var INSTANCE: AppDatabase? = null

        fun getDatabase(context: Context, scope: CoroutineScope): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                val instance = Room.databaseBuilder(
                    context.applicationContext,
                    AppDatabase::class.java,
                    "debate_database"
                )
                    .addCallback(DebateDatabaseCallback(scope))
                    .build()
                INSTANCE = instance
                instance
            }
        }
    }

    private class DebateDatabaseCallback(
        private val scope: CoroutineScope
    ) : RoomDatabase.Callback() {

        override fun onCreate(db: SupportSQLiteDatabase) {
            super.onCreate(db)
            INSTANCE?.let { database ->
                scope.launch(Dispatchers.IO) {
                    populateDatabase(database.referenceDao())
                }
            }
        }

        suspend fun populateDatabase(referenceDao: ReferenceDao) {
            // Pre-populate Problem Tags
            val tags = listOf(
                ProblemTag(category = "Strategy", name = "Dropped Extension", description = "Failed to carry through the member speech extension"),
                ProblemTag(category = "Strategy", name = "Time Management", description = "Spent too long on rebuttal, rushed substantive"),
                ProblemTag(category = "Content", name = "Superficial Analysis", description = "Arguments lacked depth or mechanisms"),
                ProblemTag(category = "Content", name = "No Impact", description = "Failed to explain why the argument matters"),
                ProblemTag(category = "Style", name = "Fast Speaking", description = "Spoke too fast for the judge to track"),
                ProblemTag(category = "Style", name = "Monotone", description = "Lack of vocal variety"),
                ProblemTag(category = "Teamwork", name = "Contradiction", description = "Contradicted partner's material"),
                ProblemTag(category = "Teamwork", name = "No Roadmap", description = "Did not signpost structure clearly")
            )
            referenceDao.insertProblemTags(tags)
        }
    }
}
