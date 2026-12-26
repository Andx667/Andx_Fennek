//! Raises or lowers the mast while the key is held, so it can stop at any height. Vehicles without a sensor (Pionier) do not offer it.
class Andx_FennekMastAction : ScriptedUserAction
{
	protected static const string SIGNAL = "Fennek_Mast_Lift"; // 0 lowered, 1 fully raised
	protected static const float DOWN = 0.01; // counts as fully lowered
	protected static const float SIGNAL_STEP = 0.001; // the engine ignores smaller changes, so this has to be less than the way of one frame
	protected static const float SEND_STEP = 0.005; // of the messages to the server

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Raises the mast. Off: lowers it")]
	protected bool m_bRaise;

	[Attribute(defvalue: "6", uiwidget: UIWidgets.EditBox, desc: "Seconds for the whole way", params: "0.1 inf")]
	protected float m_fTravelTime;

	protected SignalsManagerComponent m_Signals;
	protected bool m_bHeldHere; // the player on this machine holds the key
	protected float m_fTarget;
	protected float m_fSent;

	//------------------------------------------------------------------------------------------------
	//! Between two values from the network the other players' machines move the mast a little faster than it travels, so it does not lag behind
	protected static int FindSignal(SignalsManagerComponent signals)
	{
		return signals.AddOrFindMPSignal(SIGNAL, SIGNAL_STEP, 0.25);
	}

	//------------------------------------------------------------------------------------------------
	static bool IsLowered(SignalsManagerComponent signals)
	{
		return !signals || signals.GetSignalValue(FindSignal(signals)) < DOWN;
	}

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Signals = SignalsManagerComponent.Cast(pOwnerEntity.FindComponent(SignalsManagerComponent));
		if (m_Signals)
			FindSignal(m_Signals);
	}

	//------------------------------------------------------------------------------------------------
	protected float GetHeight()
	{
		if (!m_Signals)
			return 0;

		return m_Signals.GetSignalValue(FindSignal(m_Signals));
	}

	//------------------------------------------------------------------------------------------------
	//! Only on the server, the signal itself is replicated to all players
	protected void SetHeight(float height)
	{
		if (m_Signals && Replication.IsServer())
			m_Signals.SetSignalValue(FindSignal(m_Signals), Math.Clamp(height, 0, 1));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		Andx_FennekSensorComponent sensor = Andx_FennekSensorComponent.Cast(GetOwner().FindComponent(Andx_FennekSensorComponent));
		if (!m_Signals || !sensor || !sensor.GetMastSensor() || Andx_FennekPartComponent.IsWreck(GetOwner()))
			return false;

		if (m_bRaise)
			return GetHeight() < 0.999;

		return GetHeight() > 0.001;
	}

	//------------------------------------------------------------------------------------------------
	override void OnActionStart(IEntity pUserEntity)
	{
		m_bHeldHere = SCR_PlayerController.GetLocalControlledEntity() == pUserEntity;
		m_fTarget = GetHeight();
		m_fSent = m_fTarget;
	}

	//------------------------------------------------------------------------------------------------
	override void OnActionCanceled(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		m_bHeldHere = false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformContinuousAction(IEntity pOwnerEntity, IEntity pUserEntity, float timeSlice)
	{
		if (!m_bHeldHere)
			return;

		float end;
		float step = -timeSlice / m_fTravelTime;
		if (m_bRaise)
		{
			end = 1;
			step = -step;
		}

		m_fTarget = Math.Clamp(m_fTarget + step, 0, 1);
		SetHeight(m_fTarget); // every frame, only the message to the server is sent in steps
		if (Math.AbsFloat(m_fTarget - m_fSent) < SEND_STEP && m_fTarget != end)
			return;

		if (m_fTarget == m_fSent)
			return;

		m_fSent = m_fTarget;
		SetSendActionDataFlag();
	}

	//------------------------------------------------------------------------------------------------
	override bool HasLocalEffectOnlyScript()
	{
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! The server is enough, see SetHeight
	override bool CanBroadcastScript()
	{
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool OnSaveActionData(ScriptBitWriter writer)
	{
		writer.WriteFloat(m_fTarget);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool OnLoadActionData(ScriptBitReader reader)
	{
		float height;
		if (reader.ReadFloat(height) && !m_bHeldHere)
			SetHeight(height);

		return true;
	}

	//------------------------------------------------------------------------------------------------
	override float GetActionProgressScript(float fProgress, float timeSlice)
	{
		return GetHeight();
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_bRaise)
			outName = "Raise sensor mast";
		else
			outName = "Lower sensor mast";

		outName = string.Format("%1 (%2%%)", outName, Math.Round(GetHeight() * 100));
		return true;
	}
}
